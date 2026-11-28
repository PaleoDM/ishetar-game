/**
 * THE ISHETAR ART PACK's texture keys (content/ishetar/art/index.ts). The game names art by id
 * through catalog.json; these are the keys behind those ids. Engine-level keys and frame orders
 * (map and battle frames, UI, fx, font) are in src/art/keys.ts.
 */

/** Title art (D-080, D-081). The menus builder's title scene looks these keys up directly. */
export const TitleKey = {
  logo: 'title-logo', // the ISHETAR wordmark (about 160x44)
  backdrop: 'title-backdrop', // 256x224, one frame: the great maple over its pond (round 1: shows A)
  backdropA: 'title-backdrop-a', // round 1 candidates (D-085); the losing one goes once the user picks
  backdropB: 'title-backdrop-b',
  leaves: 'title-leaves', // 256x224, wraps both ways: falling leaves
  shimmerA: 'title-shimmer-a', // 256x224, two frames: the water shimmer for A
  shimmerB: 'title-shimmer-b', // and for B
} as const;

/** Portraits: 16x16 minis (turn strip, slot cards) and 32x32 dialogue faces. */
export const PortraitKey = {
  missTibbets: 'face-miss-tibbets',
  missTibbetsLarge: 'face-miss-tibbets-lg',
} as const;
