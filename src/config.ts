// Screen constants shared by every layer (D-058). No logic, no imports.

/** Native render resolution (SNES). Everything is drawn at this size and integer-scaled. */
export const NATIVE_WIDTH = 256;
export const NATIVE_HEIGHT = 224;

/** Size of one map / battle grid tile in native pixels: Shining Force II's 24x24 (D-097). The screen stays 256x224 (D-099). */
export const TILE = 24;

/**
 * Height of the companion panel (party strip + turn order) under the game screen, in native px.
 * It's a separate canvas at the same pixel scale as the game screen. See src/hud/bus.ts.
 */
export const HUD_HEIGHT = 112;
/** On phones the panel grows to fill the space between the game screen and the pad, within these bounds. */
export const HUD_MIN_HEIGHT = 96;
export const HUD_MAX_HEIGHT = 320;
