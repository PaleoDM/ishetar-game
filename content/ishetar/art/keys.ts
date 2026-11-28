/**
 * THE ISHETAR ART PACK's texture keys (content/ishetar/art/index.ts). The game names art by id
 * through catalog.json; these are the keys behind those ids. Engine-level keys and frame orders
 * (map and battle frames, UI, fx, font) are in src/art/keys.ts.
 */

/** Title art (D-080, D-081). The menus builder's title scene looks these keys up directly. */
export const TitleKey = {
  logo: 'title-logo', // the ISHETAR wordmark (about 160x44)
  backdrop: 'title-backdrop', // 256x224, one frame: the great maple over its pond (D-085)
  leaves: 'title-leaves', // 256x224, wraps both ways: falling leaves
  shimmer: 'title-shimmer', // 256x224, two frames: the water shimmer and the waterfall
} as const;

/** Portraits. Miss Tibbets hosts save select with a bust (D-085); her 16 and 32 px faces are retired. */
export const PortraitKey = {
  missTibbetsBust: 'bust-miss-tibbets',
} as const;

/**
 * Placeholder hero art (D-092, placeholders.ts): the map sheet, the battle sheet, the 16 px face and
 * the 32 px portrait for each hero id. Final art replaces them by id in catalog.json.
 */
export const HeroKey = {
  map: (id: string) => `map-${id}`,
  battle: (id: string) => `bat-${id}`,
  face: (id: string) => `face-${id}`,
  portrait: (id: string) => `face-${id}-lg`,
} as const;
