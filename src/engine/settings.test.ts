import { describe, expect, it } from 'vitest';
import type { SaveStorage } from './save';
import { CHARS_PER_TICK, DEFAULT_SETTINGS, SETTINGS_KEY, SettingsStore, TEXT_SPEEDS, cycleTextSpeed, loadSettings, normalizeSettings } from './settings';

const memory = (): SaveStorage & { map: Map<string, string> } => {
  const map = new Map<string, string>();
  return { map, getItem: (k) => map.get(k) ?? null, setItem: (k, v) => void map.set(k, v) };
};

describe('settings store', () => {
  it('starts at the defaults when nothing is stored', () => {
    expect(loadSettings(memory())).toEqual(DEFAULT_SETTINGS);
  });

  it('persists changes under the one device-wide key and reloads them', () => {
    const st = memory();
    const a = new SettingsStore(st);
    a.set({ textSpeed: 'fast', skipCutaways: true });
    expect([...st.map.keys()]).toEqual([SETTINGS_KEY]);
    const b = new SettingsStore(st);
    expect(b.get()).toEqual({ skipCutaways: true, autoMessages: false, textSpeed: 'fast', musicVolume: 'low', sfxVolume: 'low', consoleTheme: null });
  });

  it('repairs bad or partial stored values instead of throwing', () => {
    const st = memory();
    st.setItem(SETTINGS_KEY, '{not json');
    expect(loadSettings(st)).toEqual(DEFAULT_SETTINGS);
    st.setItem(SETTINGS_KEY, JSON.stringify({ skipCutaways: 'yes', autoMessages: true, textSpeed: 'warp' }));
    expect(loadSettings(st)).toEqual({ skipCutaways: false, autoMessages: true, textSpeed: 'normal', musicVolume: 'low', sfxVolume: 'low', consoleTheme: null });
    expect(normalizeSettings(null)).toEqual(DEFAULT_SETTINGS);
    expect(normalizeSettings(42)).toEqual(DEFAULT_SETTINGS);
  });

  it('keeps music and sound volume, defaulting to low (D-274) and repairing bad values', () => {
    expect(DEFAULT_SETTINGS.musicVolume).toBe('low');
    expect(DEFAULT_SETTINGS.sfxVolume).toBe('low');
    const st = memory();
    new SettingsStore(st).set({ musicVolume: 'off', sfxVolume: 'high' });
    expect(loadSettings(st)).toMatchObject({ musicVolume: 'off', sfxVolume: 'high' });
    expect(normalizeSettings({ musicVolume: 'loud', sfxVolume: 3 })).toMatchObject({ musicVolume: 'low', sfxVolume: 'low', consoleTheme: null });
  });

  it('notifies subscribers and attaches storage late', () => {
    const st = memory();
    st.setItem(SETTINGS_KEY, JSON.stringify({ autoMessages: true }));
    const s = new SettingsStore();
    const seen: boolean[] = [];
    s.subscribe((v) => seen.push(v.autoMessages));
    s.attach(st);
    s.set({ autoMessages: false });
    expect(seen).toEqual([true, false]);
    expect(JSON.parse(st.map.get(SETTINGS_KEY)!).autoMessages).toBe(false);
  });

  it('cycles text speed both ways and every speed has a typing rate, faster going up', () => {
    expect(cycleTextSpeed('instant')).toBe('slow');
    expect(cycleTextSpeed('slow', -1)).toBe('instant');
    const rates = TEXT_SPEEDS.map((t) => CHARS_PER_TICK[t]);
    expect([...rates].sort((x, y) => x - y)).toEqual(rates);
    expect(CHARS_PER_TICK.normal).toBe(1);
    expect(CHARS_PER_TICK.instant).toBe(Infinity);
  });
});
