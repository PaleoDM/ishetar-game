/**
 * The settings list (D-081): battle animations, auto-advance messages, text speed, music and sound volume, and on a phone the
 * console's theme (D-272). One builder for the save-select screen, the field's pause menu and the battle command menu (D-255), so
 * all edit the same device-wide store (engine/settings.ts). Confirm or right changes the highlighted value, left steps it back.
 */
import type Phaser from 'phaser';
import { cycleVolume } from '../../audio';
import { campaign } from '../../campaign';
import { consoleThemeFor, cycleConsoleTheme } from '../../campaign/consoles';
import { consoleShown } from '../../platform/console';
import { Menu, UI_DEPTH } from '../../ui';
import { cycleTextSpeed, settings, type Settings } from '../settings';

const onOff = (v: boolean) => (v ? 'ON' : 'OFF');

/** The list's width, so a caller can centre it. */
export const SETTINGS_MENU_WIDTH = 176;

interface Row {
  label: string;
  value: (s: Readonly<Settings>) => string;
  change: (s: Readonly<Settings>, step: 1 | -1) => Partial<Settings>;
}

/** The rows, in order. The console line shows only where there is a console to see and more than one theme to pick. */
function rows(): Row[] {
  const list: Row[] = [
    { label: 'Battle animations', value: (s) => onOff(!s.skipCutaways), change: (s) => ({ skipCutaways: !s.skipCutaways }) },
    { label: 'Auto-advance text', value: (s) => onOff(s.autoMessages), change: (s) => ({ autoMessages: !s.autoMessages }) },
    { label: 'Text speed', value: (s) => s.textSpeed.toUpperCase(), change: (s, d) => ({ textSpeed: cycleTextSpeed(s.textSpeed, d) }) },
    { label: 'Music volume', value: (s) => s.musicVolume.toUpperCase(), change: (s, d) => ({ musicVolume: cycleVolume(s.musicVolume, d) }) },
    { label: 'Sound volume', value: (s) => s.sfxVolume.toUpperCase(), change: (s, d) => ({ sfxVolume: cycleVolume(s.sfxVolume, d) }) },
  ];
  const themes = campaign().consoles ?? [];
  if (consoleShown() && themes.length > 1) {
    list.push({
      label: 'Console',
      value: (s) => (consoleThemeFor(themes, s.consoleTheme)?.name ?? '').toUpperCase(),
      change: (s, d) => ({ consoleTheme: cycleConsoleTheme(themes, s.consoleTheme, d) }),
    });
  }
  return list;
}

/** Opens the list at (x, y); calls `onClose` after it is destroyed (B or Back). */
export function openSettingsMenu(scene: Phaser.Scene, x: number, y: number, onClose: () => void, depth = UI_DEPTH + 10): { destroy(): void } {
  let menu: Menu | null = null;
  const list = rows();
  const close = () => {
    menu?.destroy();
    menu = null;
    onClose();
  };
  const change = (i: number, step: 1 | -1) => {
    const row = list[i];
    if (!row) return close(); // Back
    settings.set(row.change(settings.get(), step));
    build(i);
  };
  const build = (start: number) => {
    menu?.destroy();
    const s = settings.get();
    menu = new Menu(scene, x, y, [...list.map((r) => ({ label: r.label, detail: r.value(s) })), { label: 'Back' }], {
      width: SETTINGS_MENU_WIDTH,
      startIndex: start,
      onCancel: close,
      onSelect: (i) => change(i, 1),
      onSide: (i, d) => i < list.length && change(i, d),
    });
    menu.setDepth(depth);
  };
  build(0);
  return { destroy: () => menu?.destroy() };
}
