/**
 * URL SHORTCUTS (D-056): jump straight to any scene, battle or illustration, for testing and for
 * agents checking their own work. See docs/architecture.md §6.5.
 */
export type StartScene = 'field' | 'battle' | 'cutaway' | 'cutscene';

export interface Route {
  /** ?campaign=<id>. null = the default campaign. */
  campaign: string | null;
  scene: StartScene;
  /** Field: ?map=<id>&spot=<spot>. */
  map: string | null;
  spot: string | null;
  /** Battle: ?encounter=<id>. */
  encounter: string | null;
  /** Cutscene: ?id=<illustration>. */
  illustration: string | null;
  /** ?slot=N loads that save instead of starting a new game. */
  slot: number | null;
}

/** Until content/ishetar is built (status "playable"), the slice is what runs by default. */
export const DEFAULT_CAMPAIGNS = ['ishetar', 'slice'];

export function readRoute(search: string = typeof window === 'undefined' ? '' : window.location.search): Route {
  const q = new URLSearchParams(search);
  const scene = q.get('scene');
  const slot = Number(q.get('slot'));
  return {
    campaign: q.get('campaign'),
    scene: scene === 'battle' || scene === 'cutaway' || scene === 'cutscene' ? scene : 'field',
    map: q.get('map'),
    spot: q.get('spot'),
    encounter: q.get('encounter'),
    illustration: q.get('id'),
    slot: Number.isInteger(slot) && slot > 0 ? slot : null,
  };
}
