import { describe, expect, it } from 'vitest';
import { BATTLE_FRAMES, FONT_CELL_H, FONT_CELL_W, FONT_CHARS, FX_SIZE, FxKey, MAP_FRAMES, UiKey, battleFrameIndex, mapFrameIndex } from './keys';

describe('engine art keys', () => {
  it('numbers frames by their order in the sheet', () => {
    expect(MAP_FRAMES.map(mapFrameIndex)).toEqual(MAP_FRAMES.map((_, i) => i));
    expect(BATTLE_FRAMES.map(battleFrameIndex)).toEqual(BATTLE_FRAMES.map((_, i) => i));
    expect(mapFrameIndex('left1')).toBe(5);
    expect(battleFrameIndex('hurt')).toBe(7);
  });

  it('gives every effect a frame size and every key a unique texture name', () => {
    for (const key of Object.values(FxKey)) expect(FX_SIZE[key], key).toBeGreaterThan(0);
    const ui = Object.values(UiKey);
    expect(new Set(ui).size).toBe(ui.length);
  });

  it('describes a font the generator can lay out', () => {
    expect(FONT_CELL_W).toBeGreaterThan(0);
    expect(FONT_CELL_H).toBeGreaterThan(0);
    expect(new Set(FONT_CHARS).size).toBe(FONT_CHARS.length);
  });
});
