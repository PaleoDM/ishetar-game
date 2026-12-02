// Ability budgets and hit/save odds for content/ishetar (Q-5). A gate in `npm run verify` (step "abilities"):
//  1. every damaging ability of the five heroes, simulated through the rules engine's own `simulate()` at its anchor level
//     (slot 1 at every level), against a standard monster, stays within +/-20% of its power-curve 4 budget;
//  2. every heal is within +/-15% of its 6.1 budget;
//  3. every terrain ability's zone is priced per unit-turn (power-curve 9) and lands between 0.6x and 1.15x of its budget;
//  4. hit and save chances measured with the real hero stats match power-curve 3.2 within 2 points.
// Standalone:  node qa/balance/abilities.mjs
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { QA, readCampaign, readFolder } from '../lib/content.mjs';
import { loadModule } from '../lib/engine.mjs';
import { BORROWED, FIXTURE_HEROES, buildFixture } from './fixtures/powercurve.mjs';
import { S, budgetAvg, healAvg, ladderAvg, m } from './budget.mjs';

const T = JSON.parse(readFileSync(join(QA, 'balance', 'fixtures', 'powercurve-tables.json'), 'utf8'));
const OWN = 'ishetar';
const avgDice = (d) => { const x = /^(?:(\d+)\+)?(?:(\d+)d(\d+))?$/.exec(String(d)); if (!x) return Number(d); return Number(x[1] ?? 0) + (x[2] ? (Number(x[2]) * (Number(x[3]) + 1)) / 2 : 0); };
const pct = (x) => `${(x * 100).toFixed(1)}%`;

// power-curve 3.2 targets (even level, mean over levels 1 to 10): [low, high], the check allows 2 points beyond.
const ODDS = [
  ['vicas', 'attack on a standard monster', [0.70, 0.70]], ['azrael', 'attack on a standard monster', [0.70, 0.70]],
  ['rooker', 'attack on a standard monster', [0.65, 0.65]], ['thump', 'attack on a standard monster', [0.60, 0.60]],
  ['lyra', 'spell fails on a standard monster', [0.55, 0.55]], ['thump', 'spell fails on a standard monster', [0.55, 0.55]], ['rooker', 'spell fails on a standard monster', [0.60, 0.65]],
];

export async function runAbilityChecks({ n = 4000 } = {}) {
  const sim = await loadModule(join(QA, 'balance', 'measure.mjs'));
  const slice = readCampaign('slice');
  const own = readFolder(OWN);
  const base = { ...slice.files };
  for (const f of BORROWED.filter((x) => x !== 'abilities.json')) base[f] = own[f];
  sim.load('slice', buildFixture(base, own, slice.catalog), slice.catalog);
  const M = T.monsterStd_2_3;
  const rng = sim.createRng('abilities');
  const standard = (L) => Object.assign(sim.createMonsterUnit(`pc-brute-${L}`, { x: 2, y: 1 }), { hp: 9999, maxHp: 9999, defense: M.defense[L - 1], resilience: M.resilience[L - 1], magic: M.magic[L - 1], attack: M.attack[L - 1] });
  const hero = (id, L) => sim.createHeroUnit(sim.newHeroProgress(id, L), { x: 1, y: 1 });
  const abilities = Object.fromEntries(own['abilities.json'].map((a) => [a.id, a]));
  const problems = [];
  const rows = { damage: [], heal: [], zone: [], odds: [] };

  for (const id of FIXTURE_HEROES) {
    const h = own[`heroes/${id}.json`];
    for (const e of h.learnset) {
      const a = abilities[e.ability];
      if (!a) { problems.push(`${id}: learnset names unknown ability "${e.ability}"`); continue; }
      const slot1 = a.cost === 0 && e.level === 1 && h.learnset[0].ability === a.id;
      if (a.damage && (a.verb === 'damage' || a.verb === 'debuff')) {
        for (const L of slot1 ? [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] : [e.level]) {
          const r = sim.simulate(hero(id, L), a.id, standard(L), n, rng);
          const p = a.roll === 'attack' || a.roll === 'attack-then-save' ? r.hitPct / 100 : a.roll === 'save' ? r.failPct / 100 + (r.savePct / 100) * 0.5 : 1;
          const budget = budgetAvg(a, L, slot1 ? id : null) * p;
          const ratio = r.avgDamage / budget;
          const ok = (ratio >= 0.8 && ratio <= 1.2) || Math.abs(r.avgDamage - budget) <= 0.75;
          rows.damage.push({ hero: id, ability: a.id, level: L, sim: r.avgDamage, budget, ratio, ok });
          if (!ok) problems.push(`${id}/${a.id} at level ${L}: simulated ${r.avgDamage.toFixed(2)} damage per target against a budget of ${budget.toFixed(2)} (${pct(ratio)})`);
        }
      }
      if (a.heal) {
        const budget = healAvg(e.level, a.cost, a.shape);
        // A heal that grows (D-253): its dice once per level, plus the hero's stat, at the level it's learned.
        const got = a.healPerLevel ? avgDice(a.heal) * e.level + (a.healPerLevel.plus ? hero(id, e.level)[a.healPerLevel.plus] : 0) : avgDice(a.heal);
        const ratio = got / budget;
        const ok = (ratio >= 0.85 && ratio <= 1.15) || Math.abs(got - budget) <= 0.75;
        rows.heal.push({ hero: id, ability: a.id, level: e.level, got, budget, ratio, ok });
        if (!ok) problems.push(`${id}/${a.id}: heals ${got.toFixed(1)} against a budget of ${budget.toFixed(1)} (${pct(ratio)})`);
      }
      if (a.verb === 'terrain' && a.zone) {
        const z = own['zones.json'].find((x) => x.id === a.zone.id);
        if (!z) { problems.push(`${id}/${a.id}: unknown zone "${a.zone.id}"`); continue; }
        const strike = ladderAvg(e.level) * T.ladderStrike;
        const units = a.shape === 'diamond' ? 2.2 : 1.5; // power-curve 9: enemy units inside, per turn
        const unitTurns = units * a.zone.turns;
        const iv = (z.extraMoveCost ? 0.2 * unitTurns : 0)
          + (z.landDefense ? 0.15 * z.landDefense * unitTurns : 0) + (z.landResilience ? 0.15 * z.landResilience * unitTurns : 0)
          + (z.damageOnEnter ? (avgDice(z.damageOnEnter) / strike) * units : 0)
          + (z.damageAtTurnStart ? (avgDice(z.damageAtTurnStart) / strike) * unitTurns : 0)
          + (z.condition ? 0.8 * units : 0);
        const budget = m(a.cost);
        const ratio = iv / budget;
        const ok = ratio >= 0.6 && ratio <= 1.15;
        rows.zone.push({ hero: id, ability: a.id, zone: z.id, iv, budget, ratio, ok });
        if (!ok) problems.push(`${id}/${a.id}: zone worth ${iv.toFixed(2)} Strikes against a budget of ${budget.toFixed(2)} (${pct(ratio)}; allowed 60% to 115%)`);
      }
    }
  }

  // hit and save odds with the real hero stats (closed form from the engine's own attackOdds / saveOdds) and a Monte Carlo of slot 1
  const mean = (xs) => xs.reduce((a, b) => a + b, 0) / xs.length;
  const levels = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
  for (const [id, what, [lo, hi]] of ODDS) {
    const vals = levels.map((L) => { const u = hero(id, L); const mon = standard(L); return what.startsWith('attack') ? sim.attackOdds(u.attack, mon.defense).hit : 1 - sim.saveOdds(mon.resilience, u.magic); });
    const mu = mean(vals);
    const ok = mu >= lo - 0.02 - 1e-9 && mu <= hi + 0.02 + 1e-9;
    rows.odds.push({ who: id, what, mean: mu, min: Math.min(...vals), max: Math.max(...vals), target: lo === hi ? pct(lo) : `${pct(lo)} to ${pct(hi)}`, ok });
    if (!ok) problems.push(`${id} ${what}: ${pct(mu)} against ${lo === hi ? pct(lo) : `${pct(lo)} to ${pct(hi)}`} (within 2 points)`);
  }
  const monsterAvg = (f) => mean(levels.map((L) => mean(FIXTURE_HEROES.map((id) => f(hero(id, L), L)))));
  const hitsHero = monsterAvg((u, L) => sim.attackOdds(M.attack[L - 1], u.defense).hit);
  const spellFail = monsterAvg((u, L) => 1 - sim.saveOdds(u.resilience, M.magic[L - 1] + T.roles_10_1.caster.magic));
  for (const [what, v, t] of [['standard monster attack on a hero, average of five', hitsHero, 0.57], ['caster-role monster spell fails on a hero, average of five', spellFail, 0.55]]) {
    const ok = Math.abs(v - t) <= 0.02 + 1e-9;
    rows.odds.push({ who: 'monsters', what, mean: v, min: v, max: v, target: pct(t), ok });
    if (!ok) problems.push(`${what}: ${pct(v)} against ${pct(t)} (within 2 points)`);
  }
  // Monte Carlo cross-check of the slot-1 attacks through simulate()
  for (const id of ['vicas', 'azrael', 'thump', 'rooker']) {
    const a = abilities[own[`heroes/${id}.json`].learnset[0].ability];
    const hits = levels.map((L) => sim.simulate(hero(id, L), a.id, standard(L), n, rng).hitPct / 100);
    rows.odds.push({ who: id, what: `slot 1 (${a.id}) hit chance by simulate()`, mean: mean(hits), min: Math.min(...hits), max: Math.max(...hits), target: '(cross-check)', ok: true });
  }
  return { ok: problems.length === 0, problems, rows };
}

export function formatAbilityChecks(res) {
  const L = [];
  const bad = (r) => (r.ok ? '' : '  <-- OUT');
  L.push(`      ${res.rows.damage.length} damage rows, ${res.rows.heal.length} heals, ${res.rows.zone.length} zones, ${res.rows.odds.length} odds rows: ${res.problems.length ? `${res.problems.length} problem(s)` : 'all within budget'}`);
  for (const p of res.problems) L.push(`      FAIL: ${p}`);
  return L.join('\n');
}

export function markdown(res) {
  const r = (x) => x.toFixed(2);
  const out = ['# Ability budgets and hit/save odds (content/ishetar)', '', '*Generated by `npm run verify` (qa/balance/abilities.mjs). Simulated through `simulate()` against a standard monster; budgets are power-curve.md 4, 6, 9.*', ''];
  out.push('## Damage (simulated damage per target, misses and halved saves counted)', '', '| Hero | Ability | Level | Simulated | Budget | Ratio |', '| --- | --- | --- | --- | --- | --- |');
  for (const x of res.rows.damage) out.push(`| ${x.hero} | ${x.ability} | ${x.level} | ${r(x.sim)} | ${r(x.budget)} | ${(x.ratio * 100).toFixed(0)}%${x.ok ? '' : ' **OUT**'} |`);
  out.push('', '## Heals (average HP)', '', '| Hero | Ability | Level | Heals | Budget | Ratio |', '| --- | --- | --- | --- | --- | --- |');
  for (const x of res.rows.heal) out.push(`| ${x.hero} | ${x.ability} | ${x.level} | ${r(x.got)} | ${r(x.budget)} | ${(x.ratio * 100).toFixed(0)}%${x.ok ? '' : ' **OUT**'} |`);
  out.push('', '## Terrain (impact value in Strikes, power-curve 9)', '', '| Hero | Ability | Zone | Worth | Budget | Ratio |', '| --- | --- | --- | --- | --- | --- |');
  for (const x of res.rows.zone) out.push(`| ${x.hero} | ${x.ability} | ${x.zone} | ${r(x.iv)} | ${r(x.budget)} | ${(x.ratio * 100).toFixed(0)}%${x.ok ? '' : ' **OUT**'} |`);
  out.push('', '## Hit and save chances with the real hero stats (mean over levels 1 to 10; power-curve 3.2; the check allows 2 points)', '', '| Who | Roll | Mean | Min to max | Target |', '| --- | --- | --- | --- | --- |');
  for (const x of res.rows.odds) out.push(`| ${x.who} | ${x.what} | ${pct(x.mean)}${x.ok ? '' : ' **OUT**'} | ${pct(x.min)} to ${pct(x.max)} | ${x.target} |`);
  return out.join('\n') + '\n';
}

if (process.argv[1]?.endsWith('qa/balance/abilities.mjs')) {
  const res = await runAbilityChecks();
  console.log(markdown(res));
  console.log(res.ok ? 'ABILITIES OK' : `ABILITIES FAIL\n${res.problems.map((p) => `  ${p}`).join('\n')}`);
  process.exit(res.ok ? 0 : 1);
}
