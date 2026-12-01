import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import type { Plugin } from 'vite';
import { defineConfig } from 'vitest/config';

/**
 * Dev-only QA helper (promoted from the prototype, D-063): lets a hidden preview frame save
 * screenshots to disk (POST /__snap with { name, dataUrl }) so the PM can inspect game states
 * without touching the user's browser view. Files go to SNAP_DIR (default ./.snaps, gitignored).
 */
function qaSnapshots(): Plugin {
  const dir = process.env.SNAP_DIR || join(process.cwd(), '.snaps');
  return {
    name: 'qa-snapshots',
    apply: 'serve',
    configureServer(server) {
      server.middlewares.use('/__snap', (req, res) => {
        if (req.method !== 'POST') {
          res.statusCode = 405;
          res.end();
          return;
        }
        let body = '';
        req.on('data', (chunk) => (body += chunk));
        req.on('end', () => {
          try {
            const { name, dataUrl } = JSON.parse(body) as { name: string; dataUrl: string };
            const safe = String(name).replace(/[^a-z0-9_-]/gi, '_').slice(0, 60) || 'snap';
            mkdirSync(dir, { recursive: true });
            writeFileSync(join(dir, `${safe}.png`), Buffer.from(dataUrl.split(',')[1] ?? '', 'base64'));
            res.end('ok');
          } catch {
            res.statusCode = 400;
            res.end('bad snapshot');
          }
        });
      });
    },
  };
}

/**
 * Dev-only: the players' campaign portraits (D-067) for the art review page (gallery.html), served
 * read-only from ../Archive (D-002: reference only, never copied or edited). GET
 * /__source-art/<Character|Monster> Portraits/<file>.png; anything else is a 404.
 */
function sourceArt(): Plugin {
  const dir = join(process.cwd(), '..', 'Archive', 'Ishetar Web Game', 'Art Assets');
  return {
    name: 'source-art',
    apply: 'serve',
    configureServer(server) {
      server.middlewares.use('/__source-art', (req, res) => {
        const rel = decodeURIComponent((req.url ?? '').split('?')[0]).replace(/^\/+/, '');
        const file = join(dir, rel);
        if (req.method !== 'GET' || !/^(Character|Monster) Portraits\/[^/]+\.png$/.test(rel) || !existsSync(file)) {
          res.statusCode = 404;
          res.end();
          return;
        }
        res.setHeader('Content-Type', 'image/png');
        res.end(readFileSync(file));
      });
    },
  };
}

const PLAY = process.env.ISHETAR_PLAY === '1';

export default defineConfig({
  base: './',
  plugins: [qaSnapshots(), sourceArt()],
  // `npm run play` (ISHETAR_PLAY=1) is the server the user plays on, phones included: no live-reload connection at all.
  // Vite's client reloads the page whenever that connection drops and comes back (a phone switching apps or napping its
  // Wi-Fi), which threw away unsaved play (playtest note 59, D-227). Changes show on the next manual refresh. The QA
  // servers keep the default connection.
  server: { port: 5174, strictPort: true, host: true, ...(PLAY ? { hmr: false, ws: false as const } : {}) },
  preview: { port: 4174, host: true },
  build: { outDir: 'dist', assetsInlineLimit: 0 },
  test: { include: ['src/**/*.test.ts', 'content/**/*.test.ts'], environment: 'node' },
});
