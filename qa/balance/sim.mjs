// Headless battle simulation for the QA balance runner. Loaded through Vite's module runner
// (qa/lib/engine.mjs), so it can import the TypeScript rules engine directly. Nothing in src/ is changed:
// both sides are driven by the engine's own AI (`runEnemyTurn`); heroes just get an AI profile and tier from
// a small policy, because a hero unit has none (profile/tier are null until a scene sets them).
import { campaign, setActiveCampaign, tuning } from '../../src/campaign/index.ts';
import { compileCampaign } from '../../src/campaign/compile.ts';
import { createBattle, createRng, newHeroProgress, runEnemyTurn, startNextTurn } from '../../src/rules/index.ts';

/** Compile a campaign from raw files and make it active. Returns { ok, stub, building, status, errors }. Only a playable campaign is made active: a stub or a building campaign (status "building") is reported, never run. */
export function loadCampaign(id, files, catalog) {
  const r = compileCampaign(id, files, catalog);
  if (r.campaign) setActiveCampaign(r.campaign);
  return { ok: !!r.campaign, stub: !!r.stub, building: !!r.building, status: r.status, errors: r.errors, warnings: r.warnings };
}

export const activeCampaign = () => campaign();
export const encounterIds = () => Object.keys(campaign().encounters);
export const startParty = () => (campaign().manifest.start?.party ?? []).map((p) => ({ hero: p.hero, level: p.level }));

/**
 * Hero AI policy. A hero unit has no profile or tier, so choose one: the best-fitting profile the campaign
 * defines (by id) and its smartest tier. `heroes` may override per hero id. Plain data, see policy.json.
 */
export function pickPolicy(policy, heroId) {
  const t = tuning().ai;
  const want = { ...(policy.default ?? {}), ...(policy.heroes?.[heroId] ?? {}) };
  const profile = t.profiles[want.profile] ? want.profile : t.profiles.hunter ? 'hunter' : Object.keys(t.profiles)[0];
  const tier = t.tiers[want.tier] ? want.tier : t.tiers.tactical ? 'tactical' : Object.keys(t.tiers).slice(-1)[0];
  return { profile, tier };
}

/**
 * One battle, both sides on the engine's AI. `party` = [{ hero, level }]. Returns a plain result object.
 * opts: seed, maxRounds, policy, measureXp (switch level-ups off so XP is measured at a fixed level).
 */
export function runBattle(encounterId, party, opts = {}) {
  const rng = createRng(opts.seed ?? 1);
  const maxRounds = opts.maxRounds ?? 60;
  const progress = party.map((p) => ({ ...newHeroProgress(p.hero, p.level), equipped: p.equipped ?? [] }));
  const state = createBattle(encounterId, progress, opts.bag ?? {});
  const heroes = state.units.filter((u) => u.side === 'hero');
  for (const h of heroes) Object.assign(h, pickPolicy(opts.policy ?? {}, h.defId));
  const startMaxHp = heroes.map((h) => h.maxHp);
  const stat = Object.fromEntries(heroes.map((h) => [h.id, { id: h.id, hero: h.defId, level: h.level, xp: 0, xpKill: 0, damage: 0, healed: 0, kos: 0, hpEnd: 0, maxHp: h.maxHp }]));
  // `kos` counts knock-out events (a revived hero can fall twice); heroKos below counts heroes who fell at least once.
  const heroIds = new Set(heroes.map((h) => h.id));
  const eachXp = (list) => { for (const a of list ?? []) if (stat[a.unitId]) { stat[a.unitId].xp += a.amount; if (a.reason === 'kill') stat[a.unitId].xpKill += a.amount; } };
  const eachKo = (ids) => { for (const id of ids ?? []) if (stat[id]) stat[id].kos += 1; };
  let units = 0;
  const savedPerLevel = tuning().xp.perLevel;
  if (opts.measureXp) tuning().xp.perLevel = 1e9;
  try {
    for (let guard = 0; guard < 5000; guard++) {
      const t = startNextTurn(state, rng);
      for (const ev of t.events) {
        if (ev.type === 'dot') { eachXp(ev.xp); if (ev.knockedOut) eachKo([ev.unitId]); }
        else if (ev.type === 'zone') { eachXp(ev.xp); if (ev.result.knockedOut) eachKo([ev.unitId]); }
      }
      if (t.unitId === null || state.outcome !== 'ongoing') break;
      if (state.round > maxRounds) { state.outcome = 'timeout'; break; }
      const turn = runEnemyTurn(state, t.unitId, rng);
      units++;
      for (const r of [turn.result, ...turn.followUps.map((f) => f.result)]) {
        if (!r || !r.ok) continue;
        eachXp(r.xp);
        eachKo(r.knockedOut);
        if (heroIds.has(r.actorId)) {
          for (const tr of r.targets) {
            if (tr.friendlyFire || tr.unitId === r.actorId) stat[r.actorId].healed += tr.healed;
            else stat[r.actorId].damage += tr.damage;
          }
        }
      }
    }
  } finally {
    tuning().xp.perLevel = savedPerLevel;
  }
  let hpLeft = 0, hpMax = 0;
  heroes.forEach((h, i) => { stat[h.id].hpEnd = h.hp; hpLeft += h.hp; hpMax += startMaxHp[i]; });
  const foes = state.units.filter((u) => u.side === 'enemy');
  return {
    outcome: state.outcome === 'ongoing' ? 'timeout' : state.outcome,
    rounds: state.round,
    turns: units,
    hpFrac: hpMax ? hpLeft / hpMax : 0,
    heroKos: Object.values(stat).filter((s) => s.kos > 0).length,
    foesDown: foes.filter((u) => u.knockedOut).length,
    foes: foes.length,
    heroes: Object.values(stat),
  };
}

/** Run n seeded battles (seeds `${seedBase}:${i}`) and return the raw results. Deterministic. */
export function runMany(encounterId, party, n, opts = {}) {
  const out = [];
  for (let i = 0; i < n; i++) out.push(runBattle(encounterId, party, { ...opts, seed: `${opts.seedBase ?? 'verify'}:${encounterId}:${i}` }));
  return out;
}
