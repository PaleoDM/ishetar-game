/**
 * Tracker tokens, as pure functions. A pattern line is whitespace-separated tokens, one per row:
 *   C4 F#3 Bb2   a note (octave 4 holds middle C = MIDI 60)
 *   .            nothing new: the previous note keeps sounding
 *   --           note off (silence from this row)
 *   k s h o t    drums on a noise channel: kick, snare, hat, open hat, tom
 * `|` is ignored, so bars can be drawn in the text.
 */
export const DRUMS = { k: 'kick', s: 'snare', h: 'hat', o: 'openHat', t: 'tom' } as const;
export type Drum = (typeof DRUMS)[keyof typeof DRUMS];

export type Token = { kind: 'hold' } | { kind: 'off' } | { kind: 'note'; midi: number } | { kind: 'drum'; drum: Drum };

const SEMITONE: Record<string, number> = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const NOTE_RE = /^([A-G])([#b]?)(-?\d)$/;

/** MIDI number of a note name like "C4" or "Eb5", or null when it is not one. */
export function noteToMidi(name: string): number | null {
  const m = NOTE_RE.exec(name);
  if (!m) return null;
  const midi = 12 * (Number(m[3]) + 1) + SEMITONE[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0);
  return midi >= 0 && midi <= 127 ? midi : null;
}

export function midiToHz(midi: number): number {
  return 440 * Math.pow(2, (midi - 69) / 12);
}

/** Split a pattern line into its row tokens (bar lines dropped). */
export function splitLine(line: string): string[] {
  return line.split(/\s+/).filter((t) => t !== '' && t !== '|');
}

/** Read one token; `drums` says whether the channel is a noise (drum) channel. Null when it is not valid there. */
export function parseToken(tok: string, drums: boolean): Token | null {
  if (tok === '.') return { kind: 'hold' };
  if (tok === '--') return { kind: 'off' };
  if (drums) return tok in DRUMS ? { kind: 'drum', drum: DRUMS[tok as keyof typeof DRUMS] } : null;
  const midi = noteToMidi(tok);
  return midi === null ? null : { kind: 'note', midi };
}

/** A pitch given as a note name or a frequency in Hz (sound effects). */
export function pitchToHz(p: string | number): number | null {
  if (typeof p === 'number') return p > 0 ? p : null;
  const midi = noteToMidi(p);
  return midi === null ? null : midiToHz(midi);
}
