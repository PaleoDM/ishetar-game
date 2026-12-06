/**
 * ENGINE ART KEYS: the sizes, frame orders and keys every campaign's art pack must honour, plus the
 * engine's own UI textures. Campaign art (characters, tiles, backdrops, icons) is named by the pack's
 * catalog (content/<pack>/art/catalog.json). All art is generated from code (D-007, D-058): no image files.
 */

/** Map tile size: Shining Force II's 24x24 (D-097). Equal to config.ts TILE. */
export const TILE_SIZE = 24;

// ---------------------------------------------------------------------------
// Map sprites (overworld + battle grid): spritesheets, frame 24x24 (Shining Force II's, D-097): one
// tile. The feet stand on the bottom edge, centred; a taller figure may use the whole frame.
// Frame order: MAP_FRAMES.
// ---------------------------------------------------------------------------
export const MAP_SPRITE_W = 24;
export const MAP_SPRITE_H = 24;
export const MAP_FRAMES = ['down0', 'down1', 'up0', 'up1', 'left0', 'left1', 'right0', 'right1'] as const;
export type MapFrame = (typeof MAP_FRAMES)[number];
export const mapFrameIndex = (f: MapFrame) => MAP_FRAMES.indexOf(f);

// ---------------------------------------------------------------------------
// Cutaway (battle animation) sprites: spritesheets, frame 96x96 (D-097: holds every SF2 pose, the figure
// about 70 px tall). The feet stand on BATTLE_FEET_Y. Order: BATTLE_FRAMES.
// Heroes face RIGHT (they stand on the left). Monsters face LEFT (they stand on the right).
// ---------------------------------------------------------------------------
export const BATTLE_SPRITE_SIZE = 96;
/** The row of a battle frame the feet stand on (the cutaway puts it on the ground line). */
export const BATTLE_FEET_Y = 92;
export const BATTLE_FRAMES = ['idle0', 'idle1', 'attack0', 'attack1', 'attack2', 'cast0', 'cast1', 'hurt'] as const;
export type BattleFrame = (typeof BATTLE_FRAMES)[number];
export const battleFrameIndex = (f: BattleFrame) => BATTLE_FRAMES.indexOf(f);

// ---------------------------------------------------------------------------
// Portraits (D-098): 48 wide x 64 tall, Shining Force II's. A character's `portrait` texture is that size;
// the 16x16 `face` mini (turn strip, HUD chips) is separate. The companion panel shows PORTRAIT_FACE, a
// 32x32 window of the portrait around the face, on its small cards.
// ---------------------------------------------------------------------------
export const PORTRAIT_W = 48;
export const PORTRAIT_H = 64;
export const FACE_SIZE = 16;
export const PORTRAIT_FACE = { x: 8, y: 20, w: 32, h: 32 } as const;

/** Effects: spritesheets, 4 frames each. */
export const FxKey = {
  slash: 'fx-slash', // 32x32 frames: melee hit
  bolt: 'fx-bolt', // 32x32 frames: single-target spell impact
  burst: 'fx-burst', // 48x48 frames: area spell impact
  lightningStorm: 'fx-lightning-storm', // 48x48 frames: Sombra's Lightning Storm (D-461), the burst recoloured
} as const;
export const FX_SIZE: Record<(typeof FxKey)[keyof typeof FxKey], number> = {
  'fx-slash': 32,
  'fx-bolt': 32,
  'fx-burst': 48,
  'fx-lightning-storm': 48,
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
