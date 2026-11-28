/** Volume levels for the two device-wide audio settings (D-082): music and sound effects. */
export const VOLUME_LEVELS = ['off', 'low', 'medium', 'high'] as const;
export type VolumeLevel = (typeof VOLUME_LEVELS)[number];

/** Bus gains per level. Music sits lower than effects so a hit is never buried under a theme. */
export const MUSIC_GAIN: Readonly<Record<VolumeLevel, number>> = { off: 0, low: 0.2, medium: 0.4, high: 0.7 };
export const SFX_GAIN: Readonly<Record<VolumeLevel, number>> = { off: 0, low: 0.3, medium: 0.6, high: 1 };

export function isVolumeLevel(v: unknown): v is VolumeLevel {
  return (VOLUME_LEVELS as readonly unknown[]).includes(v);
}

/** The next level after `current`, wrapping; `step` -1 goes back. */
export function cycleVolume(current: VolumeLevel, step: 1 | -1 = 1): VolumeLevel {
  const i = VOLUME_LEVELS.indexOf(current);
  return VOLUME_LEVELS[(i + step + VOLUME_LEVELS.length) % VOLUME_LEVELS.length];
}
