/**
 * The audio data formats (docs/architecture.md §12), checked with zod:
 *   content/<campaign>/audio/music/<id>.json   one track each
 *   content/<campaign>/audio/sfx.json          { "sfx": { <name>: { parts: [...] } } }
 * Zod only: no WebAudio here, so the content compiler and the tests can use it in Node.
 */
import { z } from 'zod';
import { parseToken, pitchToHz, splitLine } from './notes';

const AudioId = z.string().regex(/^[A-Za-z0-9][A-Za-z0-9_-]*$/, 'ids use letters, digits, "-" and "_"');

const Envelope = z.strictObject({
  /** Seconds to rise, seconds to fall to the sustain level, the sustain level (0..1), seconds to fade after the note ends. */
  a: z.number().min(0).max(4).default(0.005),
  d: z.number().min(0).max(4).default(0.08),
  s: z.number().min(0).max(1).default(0.7),
  r: z.number().min(0).max(4).default(0.06),
});

const Vibrato = z.strictObject({
  rate: z.number().min(0.5).max(12).default(5.5),
  /** Pitch swing in cents (100 = a semitone). */
  depth: z.number().min(0).max(100).default(14),
  /** Seconds before it fades in. */
  delay: z.number().min(0).max(4).default(0.25),
});

export const ChannelSchema = z.strictObject({
  id: AudioId,
  voice: z.enum(['pulse', 'triangle', 'saw', 'fm', 'noise']),
  /** Pulse width, 0.05 to 0.95 (0.125, 0.25, 0.5 are the classic ones). */
  duty: z.number().min(0.05).max(0.95).default(0.5),
  /** fm: modulator frequency as a multiple of the note, and how hard it bends the carrier. */
  ratio: z.number().min(0.25).max(16).default(2),
  index: z.number().min(0).max(12).default(2.5),
  volume: z.number().min(0).max(1).default(0.5),
  /** Semitones added to every note. */
  transpose: z.number().int().min(-36).max(36).default(0),
  /** The part of each note's length it sounds (staccato under 1). */
  gate: z.number().min(0.05).max(1).default(0.9),
  envelope: Envelope.optional(),
  vibrato: Vibrato.optional(),
});

export const MusicSchema = z
  .strictObject({
    id: AudioId,
    name: z.string().min(1),
    /** Beats per minute. */
    tempo: z.number().min(40).max(240),
    /** Rows per beat: 2 reads as eighth notes, 4 as sixteenths. */
    rowsPerBeat: z.number().int().min(1).max(8).default(2),
    /** Rows in every pattern (16 with 2 rows per beat is two bars of 4/4). */
    patternRows: z.number().int().min(4).max(128).default(16),
    channels: z.array(ChannelSchema).min(1).max(8),
    /** pattern name -> channel id -> one line of row tokens. A channel left out is silent for that pattern. */
    patterns: z.record(AudioId, z.record(AudioId, z.string())),
    /** Pattern names, played in this order. */
    order: z.array(AudioId).min(1),
    /** Where a loop returns to (an index into `order`). */
    loopStart: z.number().int().min(0).default(0),
    /** False for a fanfare or jingle that plays once. */
    loop: z.boolean().default(true),
  })
  .superRefine((m, ctx) => {
    const fail = (message: string, path: (string | number)[]) => ctx.addIssue({ code: 'custom', message, path });
    const chans = new Map(m.channels.map((c) => [c.id, c]));
    if (chans.size !== m.channels.length) fail('duplicate channel id', ['channels']);
    m.order.forEach((p, i) => {
      if (!(p in m.patterns)) fail(`order names unknown pattern "${p}"`, ['order', i]);
    });
    if (m.loopStart >= m.order.length) fail(`loopStart ${m.loopStart} is past the end of order (${m.order.length} patterns)`, ['loopStart']);
    for (const [pname, lines] of Object.entries(m.patterns)) {
      for (const [cid, line] of Object.entries(lines)) {
        const ch = chans.get(cid);
        if (!ch) {
          fail(`pattern "${pname}" has a line for unknown channel "${cid}"`, ['patterns', pname, cid]);
          continue;
        }
        const toks = splitLine(line);
        if (toks.length > m.patternRows) fail(`pattern "${pname}" channel "${cid}" has ${toks.length} rows; patternRows is ${m.patternRows}`, ['patterns', pname, cid]);
        for (const t of toks) {
          if (!parseToken(t, ch.voice === 'noise')) {
            fail(`pattern "${pname}" channel "${cid}": "${t}" is not a ${ch.voice === 'noise' ? 'drum (k s h o t)' : 'note (like C4, F#3, Bb2)'}, "." or "--"`, ['patterns', pname, cid]);
            break;
          }
        }
      }
    }
  });
/**
 * A track that is a sound file instead of notes (Q-22, D-152): `file` names a file in `content/<campaign>/audio/files/`. It plays and loops
 * through the same music bus as the synth tracks, so the volume setting and mute work on it too.
 */
export const FileMusicSchema = z.strictObject({
  id: AudioId,
  name: z.string().min(1),
  file: z.string().regex(/^[A-Za-z0-9][A-Za-z0-9._-]*\.(mp3|ogg|wav|m4a)$/, 'a file name in audio/files/ (mp3, ogg, wav or m4a)'),
  /** False for a one-off. */
  loop: z.boolean().default(true),
});
/** Either kind of music track: notes (`MusicSchema`) or a file (`FileMusicSchema`). */
export const AnyMusicSchema = z.union([FileMusicSchema, MusicSchema]);
export type FileMusic = z.infer<typeof FileMusicSchema>;
export const isFileMusic = (m: AnyMusic): m is FileMusic => 'file' in m;
export type Music = z.infer<typeof MusicSchema>;
export type AnyMusic = Music | FileMusic;
export type MusicInput = z.input<typeof MusicSchema>;
export type Channel = z.infer<typeof ChannelSchema>;

const Pitch = z.union([z.string(), z.number()]).refine((p) => pitchToHz(p) !== null, 'a note name like "C5" or a frequency in Hz');

export const SfxPartSchema = z.strictObject({
  wave: z.enum(['pulse', 'triangle', 'saw', 'sine', 'noise']),
  duty: z.number().min(0.05).max(0.95).default(0.5),
  /** Start pitch and (optional) end pitch: the sound glides between them. Unused by noise. */
  from: Pitch.optional(),
  to: Pitch.optional(),
  /** Seconds after the effect starts. */
  at: z.number().min(0).max(4).default(0),
  dur: z.number().min(0.01).max(3),
  volume: z.number().min(0).max(1).default(0.5),
  /** Seconds to fade in (default a click-free 3 ms). */
  attack: z.number().min(0).max(1).default(0.003),
  /** Noise only: a lowpass (`lowpass`) or highpass (`highpass`) corner in Hz. */
  lowpass: z.number().min(40).max(20000).optional(),
  highpass: z.number().min(40).max(20000).optional(),
});

export const SfxDefSchema = z.strictObject({
  parts: z.array(SfxPartSchema).min(1).max(12),
  /** What it is, for the review page. */
  note: z.string().default(''),
});

export const SfxFileSchema = z
  .strictObject({ sfx: z.record(AudioId, SfxDefSchema) })
  .superRefine((f, ctx) => {
    for (const [id, def] of Object.entries(f.sfx))
      def.parts.forEach((p, i) => {
        if (p.wave !== 'noise' && p.from === undefined) ctx.addIssue({ code: 'custom', message: `"${p.wave}" part needs "from" (a note or Hz)`, path: ['sfx', id, 'parts', i] });
      });
  });
export type SfxDef = z.infer<typeof SfxDefSchema>;
export type SfxPart = z.infer<typeof SfxPartSchema>;

/** Everything a campaign's audio folder holds, after validation. */
export interface AudioBank {
  music: Record<string, AnyMusic>;
  sfx: Record<string, SfxDef>;
}

/** The engine's sound-effect names: what the game asks for. A campaign's sfx.json defines each (missing ones are silent). */
export const SFX_EVENTS = ['menuMove', 'confirm', 'cancel', 'hit', 'miss', 'crit', 'heal', 'levelUp', 'door', 'blip'] as const;
export type SfxEvent = (typeof SFX_EVENTS)[number];
