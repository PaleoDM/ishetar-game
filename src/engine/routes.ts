/**
 * URL SHORTCUTS (D-056): jump straight to any scene, battle or illustration, for testing and for
 * agents checking their own work. See docs/architecture.md §6.5.
 */
export type StartScene = 'title' | 'saves' | 'heroes' | 'field' | 'battle' | 'cutaway' | 'cutscene';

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
  /** ?debug=1: with a dev build, the dev tools (the title's scene select, Auto win). */
  debug: boolean;
  /** ?at=<checkpoint id> (with ?debug=1, dev build): start straight at a dev checkpoint (content dev-checkpoints.json). */
  at: string | null;
}

/**
 * The campaigns the default boot tries, in order; the first that compiles as playable wins. Only a
 * "playable" campaign compiles to a `Campaign`, so a stub or a "building" folder (architecture 3.2) is skipped.
 * content/ishetar is playable (Q-17), so it is the game; the slice is reached with ?campaign=slice.
 */
export const DEFAULT_CAMPAIGNS = ['ishetar', 'slice'];

export function readRoute(search: string = typeof window === 'undefined' ? '' : window.location.search): Route {
  const q = new URLSearchParams(search);
  const scene = q.get('scene');
  const slot = Number(q.get('slot'));
  const map = q.get('map');
  const spot = q.get('spot');
  const encounter = q.get('encounter');
  const illustration = q.get('id');
  const slotN = Number.isInteger(slot) && slot > 0 ? slot : null;
  // No ?scene= starts the game at the title. A URL written before the title existed (it named a map,
  // spot, encounter, id or slot but no scene) still goes straight to the field, exactly as it did.
  const legacyDirect = !!(map || spot || encounter || illustration || slotN);
  const start: StartScene =
    scene === 'title' || scene === 'saves' || scene === 'heroes' || scene === 'field' || scene === 'battle' || scene === 'cutaway' || scene === 'cutscene'
      ? scene
      : scene
        ? 'field' // an unknown name fell back to the field before, and still does
        : legacyDirect
          ? 'field'
          : 'title';
  return { campaign: q.get('campaign'), scene: start, map, spot, encounter, illustration, slot: slotN, debug: q.get('debug') === '1', at: q.get('at') };
}
