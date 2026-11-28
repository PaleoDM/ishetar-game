// verify's own Vite dev server, on a free port starting at 5199. Never touches the PM's server on 5174:
// that port is refused outright, and a port in use is skipped, never taken over.
import net from 'node:net';
import { createServer } from 'vite';
import { ROOT } from './content.mjs';

const FORBIDDEN = new Set([5174]);

function free(port) {
  return new Promise((resolve) => {
    const s = net.createServer();
    s.once('error', () => resolve(false));
    s.once('listening', () => s.close(() => resolve(true)));
    s.listen(port, '127.0.0.1');
  });
}

/** Start the dev server. Returns { url, port, close() }. */
export async function startServer(first = 5199) {
  let port = first;
  while (FORBIDDEN.has(port) || !(await free(port))) {
    port++;
    if (port > first + 60) throw new Error(`no free port near ${first}`);
  }
  const server = await createServer({
    root: ROOT,
    logLevel: 'error',
    clearScreen: false,
    server: { port, strictPort: true, host: '127.0.0.1', hmr: false, watch: null },
    optimizeDeps: { noDiscovery: false },
  });
  await server.listen();
  return { url: `http://127.0.0.1:${port}`, port, close: () => server.close() };
}
