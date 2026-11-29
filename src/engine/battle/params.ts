/**
 * URL options for the battle scene:
 *   ?seed=N     a fixed random seed
 *   ?debug=1    in a dev build, the "Auto win (dev)" command in the hero menu (Q-32), and nothing else
 *   ?ai=1       the enemy AI's trace overlay (the scores of the moves it considered), off unless asked for (note 35)
 *   ?cutaways=0 no attack scenes
 */
export interface BattleParams {
  seed: number | undefined;
  /** `?debug=1`: Auto win in a dev build. */
  debug: boolean;
  /** `?ai=1`: the AI trace overlay. */
  ai: boolean;
  cutaways: boolean;
}

export function battleParams(search: string = window.location.search): BattleParams {
  const q = new URLSearchParams(search);
  const seed = q.get('seed');
  const n = seed === null ? NaN : Number(seed);
  return { seed: Number.isFinite(n) ? n : undefined, debug: q.get('debug') === '1', ai: q.get('ai') === '1', cutaways: q.get('cutaways') !== '0' };
}
