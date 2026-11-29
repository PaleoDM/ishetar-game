/** URL options for the battle scene: ?seed=N, ?debug=1 (AI overlay; in a dev build also an "Auto win (dev)" command in the hero menu, Q-32), ?cutaways=0. */
export interface BattleParams {
  seed: number | undefined;
  debug: boolean;
  cutaways: boolean;
}

export function battleParams(search: string = window.location.search): BattleParams {
  const q = new URLSearchParams(search);
  const seed = q.get('seed');
  const n = seed === null ? NaN : Number(seed);
  return { seed: Number.isFinite(n) ? n : undefined, debug: q.get('debug') === '1', cutaways: q.get('cutaways') !== '0' };
}
