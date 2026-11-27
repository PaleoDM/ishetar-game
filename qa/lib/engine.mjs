// Load a TypeScript-importing module through Vite's module runner (what scripts/validate-content.mjs does),
// so Node-side QA scripts can drive the rules engine without a browser or a build.
import { runnerImport } from 'vite';
import { ROOT } from './content.mjs';

export async function loadModule(path) {
  const { module } = await runnerImport(path, { root: ROOT, configFile: false, logLevel: 'error' });
  return module;
}
