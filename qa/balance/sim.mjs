// Headless battle simulation for the QA balance runner. Loaded through Vite's module runner
// (qa/lib/engine.mjs), so it can import the TypeScript rules engine directly. Nothing in src/ is changed:
// both sides are driven by the engine's own AI (`runEnemyTurn`); heroes just get an AI profile and tier from
// a small policy, because a hero unit has none (profile/tier are null until a scene sets them).
import { campaign, setActiveCampaign, setChapterSource, tuning, xpToNext } from '../../src/campaign/index.ts';
import { compileCampaign } from '../../src/campaign/compile.ts';
import { concludeBattle, createBattle, createRng, newHeroProgress, runEnemyTurn, startNextTurn } from '../../src/rules/index.ts';

export { xpToNext };

/** Compile a campaign from raw files and make it active. Returns { ok, stub, building, status, errors }. Only a playable campaign is made active: a stub or a building campaign (status "building") is reported, never run. */
export function loadCampaign(id, files, catalog) {
  const r = compileCampaign(id, files, catalog);
  if (r.campaign) setActiveCampaign(r.campaign);
  return { ok: !!r.campaign, stub: !!r.stub, building: !!r.building, status: r.status, errors: r.errors, warnings: r.warnings };
}

/** The chapter the simulated party is in (its level cap): 1 unless a job says otherwise (Chapter 2's report plays chapter 2, cap 5). */
export const setChapter = (n) => setChapterSource(() => n);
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
 * opts: seed, maxRounds, policy. Nobody levels during a battle (D-208), so XP is measured at the party's starting level.
 */
export function runBattle(encounterId, party, opts = {}) {
  return fight(encounterId, progressOf(party), opts).result;
}

/** HeroProgress for a party [{ hero, level }]: full HP and pool, no XP, no gear. */
export const progressOf = (party) => party.map((p) => ({ ...newHeroProgress(p.hero, p.level), equipped: p.equipped ?? [] }));

/**
 * One battle from persisted hero progress (HeroProgress[]: level, XP, gear...), both sides on the engine's AI. Returns the plain
 * result (as runBattle) and what `concludeBattle` writes back after it: the heroes with their XP banked and their levels paid out
 * (D-208), the drops, the levels gained. The chain a campaign plays (qa/balance/pacing.mjs) carries `conclusion.heroes` forward.
 */
export function fight(encounterId, progress, opts = {}) {
  const rng = createRng(opts.seed ?? 1);
  const maxRounds = opts.maxRounds ?? 60;
  const state = createBattle(encounterId, progress, opts.bag ?? {});
  const heroes = state.units.filter((u) => u.side === 'hero');
  for (const h of heroes) Object.assign(h, pickPolicy(opts.policy ?? {}, h.defId));
  const startMaxHp = heroes.map((h) => h.maxHp);
  const stat = Object.fromEntries(heroes.map((h) => [h.id, { id: h.id, hero: h.defId, level: h.level, xp: 0, xpKill: 0, xpBy: {}, damage: 0, healed: 0, kos: 0, hpEnd: 0, maxHp: h.maxHp }]));
  // `kos` counts knock-out events (a revived hero can fall twice); heroKos below counts heroes who fell at least once.
  const heroIds = new Set(heroes.map((h) => h.id));
  const eachXp = (list) => { for (const a of list ?? []) if (stat[a.unitId]) { stat[a.unitId].xp += a.amount; stat[a.unitId].xpBy[a.label] = (stat[a.unitId].xpBy[a.label] ?? 0) + a.amount; if (a.reason === 'kill') stat[a.unitId].xpKill += a.amount; } };
  const eachKo = (ids) => { for (const id of ids ?? []) if (stat[id]) stat[id].kos += 1; };
  let units = 0;
  {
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
  }
  let hpLeft = 0, hpMax = 0;
  heroes.forEach((h, i) => { stat[h.id].hpEnd = h.hp; hpLeft += h.hp; hpMax += startMaxHp[i]; });
  const foes = state.units.filter((u) => u.side === 'enemy');
  const result = {
    outcome: state.outcome === 'ongoing' ? 'timeout' : state.outcome,
    rounds: state.round,
    turns: units,
    hpFrac: hpMax ? hpLeft / hpMax : 0,
    heroKos: Object.values(stat).filter((s) => s.kos > 0).length,
    foesDown: foes.filter((u) => u.knockedOut).length,
    foes: foes.length,
    heroes: Object.values(stat),
  };
  // After the result is taken: the end-of-battle sequence pays out the levels (a timeout counts as a defeat that keeps its XP).
  const conclusion = concludeBattle(state, rng, 0, []);
  return { result, conclusion };
}

/** Run n seeded battles (seeds `${seedBase}:${i}`) and return the raw results. Deterministic. */
export function runMany(encounterId, party, n, opts = {}) {
  const out = [];
  for (let i = 0; i < n; i++) out.push(runBattle(encounterId, party, { ...opts, seed: `${opts.seedBase ?? 'verify'}:${encounterId}:${i}` }));
  return out;
}

/**
 * Play a campaign's battles in order with one party carried from each to the next (qa/balance/pacing.mjs). `order` is the encounter ids;
 * `start` the start party [{ hero, level }]. The party is played at its CURRENT levels (not the levels an encounter file is tuned for),
 * rests between battles (full HP and pool, nobody down, no conditions) and uses no items. Levels are paid out at the end of each battle (D-208).
 *  - mode 'wins': a lost try is thrown away (the party goes back to how it was) and the battle is tried again on a new seed, up to
 *    `maxTries` times: the levels are those of a party that wins every battle, which is the XP rules measured without the balance of the fights.
 *  - mode 'keep': a lost try keeps its XP (D-208: "the XP earned is kept"), as the game does, and the battle is played again, up to `maxTries` times.
 * Returns one entry per battle: the levels, level-plus-progress and XP gained per hero, and how many tries it took.
 */
export function runChain(order, start, i, opts = {}) {
  const mode = opts.mode ?? 'wins';
  const maxTries = opts.maxTries ?? (mode === 'wins' ? 6 : 3);
  const rest = (h) => ({ ...h, hp: h.maxHp, mana: h.maxMana, conditions: [], knockedOut: false });
  const frac = (h) => h.level + h.xp / xpToNext(h.level);
  let party = progressOf(start);
  const chain = [];
  for (const id of order) {
    const gained = Object.fromEntries(party.map((h) => [h.id, 0]));
    const by = Object.fromEntries(party.map((h) => [h.id, {}]));
    let tries = 0;
    let firstWin = null;
    let won = false;
    let next = party;
    while (tries < maxTries && !won) {
      tries++;
      const { result, conclusion } = fight(id, party.map(rest), { seed: `pacing:${id}:${i}:${tries}`, policy: opts.policy, maxRounds: opts.maxRounds ?? 60 });
      won = result.outcome === 'victory';
      if (firstWin === null) firstWin = won;
      if (mode === 'keep' || won || tries === maxTries) {
        next = conclusion.heroes;
        for (const h of result.heroes) {
          gained[h.hero] += h.xp;
          for (const [k, v] of Object.entries(h.xpBy)) by[h.hero][k] = (by[h.hero][k] ?? 0) + v;
        }
      }
      if (mode === 'keep') party = conclusion.heroes;
    }
    party = next;
    chain.push({
      level: Object.fromEntries(party.map((h) => [h.id, h.level])),
      frac: Object.fromEntries(party.map((h) => [h.id, frac(h)])),
      xp: gained,
      xpBy: by,
      tries,
      firstWin,
      won,
    });
  }
  return chain;
}
