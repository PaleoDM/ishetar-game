/**
 * The settings list (D-081): battle animations, auto-advance messages, text speed, music and sound volume. One builder for
 * the save-select screen, the field's pause menu and the battle command menu (D-255), so both edit the same device-wide store
 * (engine/settings.ts). Confirm or right changes the highlighted value, left steps a speed back.
 */
import type Phaser from 'phaser';
import { cycleVolume } from '../../audio';
import { Menu, UI_DEPTH } from '../../ui';
import { cycleTextSpeed, settings } from '../settings';

const onOff = (v: boolean) => (v ? 'ON' : 'OFF');

/** The list's width, so a caller can centre it. */
export const SETTINGS_MENU_WIDTH = 176;

/** Opens the list at (x, y); calls `onClose` after it is destroyed (B or Back). */
export function openSettingsMenu(scene: Phaser.Scene, x: number, y: number, onClose: () => void, depth = UI_DEPTH + 10): { destroy(): void } {
  let menu: Menu | null = null;
  const close = () => {
    menu?.destroy();
    menu = null;
    onClose();
  };
  const change = (i: number, step: 1 | -1) => {
    const s = settings.get();
    if (i === 0) settings.set({ skipCutaways: !s.skipCutaways });
    else if (i === 1) settings.set({ autoMessages: !s.autoMessages });
    else if (i === 2) settings.set({ textSpeed: cycleTextSpeed(s.textSpeed, step) });
    else if (i === 3) settings.set({ musicVolume: cycleVolume(s.musicVolume, step) });
    else if (i === 4) settings.set({ sfxVolume: cycleVolume(s.sfxVolume, step) });
    else return close();
    build(i);
  };
  const build = (start: number) => {
    menu?.destroy();
    const s = settings.get();
    menu = new Menu(
      scene,
      x,
      y,
      [
        { label: 'Battle animations', detail: onOff(!s.skipCutaways) },
        { label: 'Auto-advance text', detail: onOff(s.autoMessages) },
        { label: 'Text speed', detail: s.textSpeed.toUpperCase() },
        { label: 'Music volume', detail: s.musicVolume.toUpperCase() },
        { label: 'Sound volume', detail: s.sfxVolume.toUpperCase() },
        { label: 'Back' },
      ],
      {
        width: SETTINGS_MENU_WIDTH,
        startIndex: start,
        onCancel: close,
        onSelect: (i) => change(i, 1),
        onSide: (i, d) => i < 5 && change(i, d),
      },
    );
    menu.setDepth(depth);
  };
  build(0);
  return { destroy: () => menu?.destroy() };
}
