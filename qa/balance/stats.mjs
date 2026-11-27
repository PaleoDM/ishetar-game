// Small statistics helpers shared by the balance runner and the power-curve report.
export const mean = (xs) => (xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : 0);
export const sum = (xs) => xs.reduce((a, b) => a + b, 0);

/** Wilson score interval for a proportion (95%). */
export function wilson(wins, n, z = 1.96) {
  if (!n) return [0, 0];
  const p = wins / n;
  const d = 1 + (z * z) / n;
  const c = p + (z * z) / (2 * n);
  const m = z * Math.sqrt((p * (1 - p)) / n + (z * z) / (4 * n * n));
  return [Math.max(0, (c - m) / d), Math.min(1, (c + m) / d)];
}

export const pct = (x, d = 0) => `${(x * 100).toFixed(d)}%`;
export const fix = (x, d = 1) => (Number.isFinite(x) ? x.toFixed(d) : 'n/a');

/** Summarise a list of runBattle results (sim.mjs). */
export function summarize(results) {
  const n = results.length;
  const wins = results.filter((r) => r.outcome === 'victory');
  const heroes = new Map();
  for (const r of results) {
    for (const h of r.heroes) {
      const e = heroes.get(h.id) ?? { id: h.id, hero: h.hero, level: h.level, xp: [], xpKill: [], damage: [], healed: [], kos: [] };
      e.xp.push(h.xp); e.xpKill.push(h.xpKill); e.damage.push(h.damage); e.healed.push(h.healed); e.kos.push(h.kos);
      heroes.set(h.id, e);
    }
  }
  const totalDamage = sum([...heroes.values()].map((h) => sum(h.damage)));
  return {
    n,
    wins: wins.length,
    winRate: n ? wins.length / n : 0,
    winCi: wilson(wins.length, n),
    defeats: results.filter((r) => r.outcome === 'defeat').length,
    timeouts: results.filter((r) => r.outcome === 'timeout').length,
    rounds: mean(results.map((r) => r.rounds)),
    kos: mean(results.map((r) => r.heroKos)),
    hpLeftWins: mean(wins.map((r) => r.hpFrac)),
    hpLeftAll: mean(results.map((r) => r.hpFrac)),
    heroes: [...heroes.values()].map((h) => ({
      id: h.id, hero: h.hero, level: h.level,
      xp: mean(h.xp), xpKill: mean(h.xpKill), damage: mean(h.damage), healed: mean(h.healed), kos: mean(h.kos),
      damageShare: totalDamage ? sum(h.damage) / totalDamage : 0,
    })),
  };
}
