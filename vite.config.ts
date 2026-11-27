import { mkdirSync, writeFileSync } from 'node:fs';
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

export default defineConfig({
  base: './',
  plugins: [qaSnapshots()],
  server: { port: 5174, strictPort: true, host: true },
  preview: { port: 4174, host: true },
  build: { outDir: 'dist', assetsInlineLimit: 0 },
  test: { include: ['src/**/*.test.ts', 'content/**/*.test.ts'], environment: 'node' },
});
