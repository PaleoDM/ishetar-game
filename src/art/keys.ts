/**
 * ENGINE ART KEYS: the sizes, frame orders and keys every campaign's art pack must honour, plus the
 * engine's own UI textures. Campaign art (characters, tiles, backdrops, icons) is named by the pack's
 * catalog (content/<pack>/art/catalog.json). All art is generated from code (D-007, D-058): no image files.
 */

export const TILE_SIZE = 16;

// ---------------------------------------------------------------------------
// Map sprites (overworld + battle grid): spritesheets, frame 16 wide x 24 tall.
// The bottom 16px sit on the tile; the top 8px overlap the tile above.
// Frame order: MAP_FRAMES.
// ---------------------------------------------------------------------------
export const MAP_SPRITE_W = 16;
export const MAP_SPRITE_H = 24;
export const MAP_FRAMES = ['down0', 'down1', 'up0', 'up1', 'left0', 'left1', 'right0', 'right1'] as const;
export type MapFrame = (typeof MAP_FRAMES)[number];
export const mapFrameIndex = (f: MapFrame) => MAP_FRAMES.indexOf(f);

// ---------------------------------------------------------------------------
// Cutaway (battle animation) sprites: spritesheets, frame 64x64. Order: BATTLE_FRAMES.
// Heroes face RIGHT (they stand on the left). Monsters face LEFT (they stand on the right).
// ---------------------------------------------------------------------------
export const BATTLE_SPRITE_SIZE = 64;
export const BATTLE_FRAMES = ['idle0', 'idle1', 'attack0', 'attack1', 'attack2', 'cast0', 'cast1', 'hurt'] as const;
export type BattleFrame = (typeof BATTLE_FRAMES)[number];
export const battleFrameIndex = (f: BattleFrame) => BATTLE_FRAMES.indexOf(f);

/** Effects: spritesheets, 4 frames each. */
export const FxKey = {
  slash: 'fx-slash', // 32x32 frames: melee hit
  bolt: 'fx-bolt', // 32x32 frames: single-target spell impact
  burst: 'fx-burst', // 48x48 frames: area spell impact
} as const;
export const FX_SIZE: Record<(typeof FxKey)[keyof typeof FxKey], number> = {
  'fx-slash': 32,
  'fx-bolt': 32,
  'fx-burst': 48,
};

// ---------------------------------------------------------------------------
// UI.
// ---------------------------------------------------------------------------
export const UiKey = {
  window: 'ui-window', // 24x24, 8px corners: use as a 9-slice frame
  cursor: 'ui-cursor', // 8x8 spritesheet, 2 frames (bob)
  tileCursor: 'ui-tile-cursor', // 16x16 spritesheet, 2 frames: grid selection corners
} as const;

/**
 * Pixel font. A fixed-width bitmap font registered so scenes can do:
 *   scene.add.bitmapText(x, y, FONT_KEY, 'TEXT')
 * Glyph cell FONT_CELL_W x FONT_CELL_H, white glyphs (tint for color), chars FONT_CHARS.
 * Prefer the UI kit's text helper over raw bitmapText (it adds the drop shadow).
 */
export const FONT_KEY = 'font-main';
export const FONT_CELL_W = 6;
export const FONT_CELL_H = 8;
export const FONT_CHARS =
  ' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~';
