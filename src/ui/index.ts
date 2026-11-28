/**
 * UI KIT. Scenes build all UI from these pieces: PixelText, UiWindow, Menu, showDialogue,
 * askDialogue, StatBar, floatText and fadeTo. Text is the code-generated pixel font and windows
 * are 9-sliced, both from src/art.
 *
 * All coordinates are native pixels (NATIVE_WIDTH x NATIVE_HEIGHT, 256x224). All UI objects default to scrollFactor 0
 * (they stay fixed on screen when the camera moves) and depth 1000+.
 */

export * from './text';
export * from './window';
export * from './menu';
export * from './infoPanel';
export * from './dialogue';
export * from './statbar';
export * from './effects';
export { wrapText } from './wrap';
export * from './domOverlay';
