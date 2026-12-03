/**
 * PLAYER SETTINGS (D-081, docs/architecture.md §9.3): device-wide preferences, not save data.
 * One storage key (`ishetar:settings`) shared by every campaign and slot, read by the scenes and
 * edited by the settings menu and the field's pause menu. Pure: storage is passed in.
 */
import { isVolumeLevel, type VolumeLevel } from '../audio/levels';
import type { SaveStorage } from './save';

export const SETTINGS_KEY = 'ishetar:settings';
export const SETTINGS_VERSION = 1;

export const TEXT_SPEEDS = ['slow', 'normal', 'fast', 'instant'] as const;
export type TextSpeed = (typeof TEXT_SPEEDS)[number];

export interface Settings {
  /** Battle animations off (D-010, D-061: the map's box then carries full results). */
  skipCutaways: boolean;
  /** Messages close by themselves instead of waiting for a press (D-060 default: off). */
  autoMessages: boolean;
  /** How fast the text box types. */
  textSpeed: TextSpeed;
  /** Music and sound-effect volume (D-114): off, low, medium or high. Low by default (D-274). */
  musicVolume: VolumeLevel;
  sfxVolume: VolumeLevel;
  /** The phone console's theme id (D-272), from the campaign's consoles.json; null (or an id the campaign lacks) is its default. */
  consoleTheme: string | null;
}

export const DEFAULT_SETTINGS: Readonly<Settings> = { skipCutaways: false, autoMessages: false, textSpeed: 'normal', musicVolume: 'low', sfxVolume: 'low', consoleTheme: null };

/** Characters the text box reveals per 22 ms tick. `Infinity` shows the whole page at once. */
export const CHARS_PER_TICK: Readonly<Record<TextSpeed, number>> = { slow: 0.5, normal: 1, fast: 2.5, instant: Infinity };

/** Fill in anything missing or invalid from the defaults, so a stale or hand-edited value never breaks a scene. */
export function normalizeSettings(raw: unknown): Settings {
  const r = (typeof raw === 'object' && raw !== null ? raw : {}) as Record<string, unknown>;
  const speed = (TEXT_SPEEDS as readonly unknown[]).includes(r.textSpeed) ? (r.textSpeed as TextSpeed) : DEFAULT_SETTINGS.textSpeed;
  return {
    skipCutaways: typeof r.skipCutaways === 'boolean' ? r.skipCutaways : DEFAULT_SETTINGS.skipCutaways,
    autoMessages: typeof r.autoMessages === 'boolean' ? r.autoMessages : DEFAULT_SETTINGS.autoMessages,
    textSpeed: speed,
    musicVolume: isVolumeLevel(r.musicVolume) ? r.musicVolume : DEFAULT_SETTINGS.musicVolume,
    sfxVolume: isVolumeLevel(r.sfxVolume) ? r.sfxVolume : DEFAULT_SETTINGS.sfxVolume,
    consoleTheme: typeof r.consoleTheme === 'string' && r.consoleTheme ? r.consoleTheme : DEFAULT_SETTINGS.consoleTheme,
  };
}

export function loadSettings(storage: SaveStorage): Settings {
  try {
    const raw = storage.getItem(SETTINGS_KEY);
    return normalizeSettings(raw ? JSON.parse(raw) : null);
  } catch {
    return { ...DEFAULT_SETTINGS };
  }
}

export function saveSettings(storage: SaveStorage, s: Settings): void {
  try {
    storage.setItem(SETTINGS_KEY, JSON.stringify({ v: SETTINGS_VERSION, ...s }));
  } catch {
    // Storage full or blocked: the setting still holds for this session.
  }
}

/** The next value after `current`, wrapping; `step` -1 goes back. */
export function cycleTextSpeed(current: TextSpeed, step: 1 | -1 = 1): TextSpeed {
  const i = TEXT_SPEEDS.indexOf(current);
  return TEXT_SPEEDS[(i + step + TEXT_SPEEDS.length) % TEXT_SPEEDS.length];
}

type Listener = (s: Readonly<Settings>) => void;

export class SettingsStore {
  private value: Settings = { ...DEFAULT_SETTINGS };
  private listeners = new Set<Listener>();

  constructor(private storage: SaveStorage | null = null) {
    if (storage) this.value = loadSettings(storage);
  }

  /** Bind (or re-bind) to storage and load what it holds. The engine does this once at boot. */
  attach(storage: SaveStorage): void {
    this.storage = storage;
    this.value = loadSettings(storage);
    this.emit();
  }

  get(): Readonly<Settings> {
    return this.value;
  }

  /** Merge a change, persist it, and tell subscribers. */
  set(patch: Partial<Settings>): void {
    this.value = normalizeSettings({ ...this.value, ...patch });
    if (this.storage) saveSettings(this.storage, this.value);
    this.emit();
  }

  subscribe(fn: Listener): () => void {
    this.listeners.add(fn);
    return () => this.listeners.delete(fn);
  }

  private emit(): void {
    for (const fn of [...this.listeners]) fn(this.value);
  }
}

/** The running game's settings. Scenes read `settings.get().autoMessages` etc. at the moment they need it. */
export const settings = new SettingsStore();
