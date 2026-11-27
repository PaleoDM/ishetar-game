/**
 * Cutaway ground keys, shared by the engine's cutaway scene and every art pack. The pack draws the
 * backdrops and these ground strips (content/<pack>/art/backdrops.ts); the engine only needs the keys.
 * The ground continues each backdrop below its 112px, and a dithered shadow sits under each fighter.
 */
export const CUT_GROUND_H = 48;
export const CutGroundKey = { field: 'bg-field-ground', forest: 'bg-forest-ground' } as const;
export const CUT_SHADOW_KEY = 'cut-shadow';
