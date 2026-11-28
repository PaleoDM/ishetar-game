// Engine side of the ability and hit/save checks (qa/balance/abilities.mjs). Loaded through Vite's module runner
// (qa/lib/engine.mjs), so it can import the TypeScript rules engine: it compiles the measurement fixture (the real Ishetar
// heroes and rules on the slice's maps and art, see fixtures/powercurve.mjs) and hands the engine's own helpers back.
import { campaign, setActiveCampaign } from '../../src/campaign/index.ts';
import { compileCampaign } from '../../src/campaign/compile.ts';
import { attackOdds, createHeroUnit, createMonsterUnit, createRng, newHeroProgress, saveOdds, simulate } from '../../src/rules/index.ts';

export function load(id, files, catalog) {
  const r = compileCampaign(id, files, catalog);
  if (!r.campaign) throw new Error(`does not compile: ${r.errors.join('; ')}`);
  setActiveCampaign(r.campaign);
  return r.campaign;
}
export { campaign, attackOdds, createHeroUnit, createMonsterUnit, createRng, newHeroProgress, saveOdds, simulate };
