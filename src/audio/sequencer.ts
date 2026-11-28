/**
 * THE SEQUENCER, as pure functions (no WebAudio, no clock of its own): a track is flattened to events on a row
 * grid, and `scheduleWindow` hands back every note whose start time falls in the next stretch of audio time,
 * wrapping at the loop point. The engine calls it every few tens of milliseconds with `ctx.currentTime + lookahead`
 * (the usual "tale of two clocks" scheduler), so timing is the audio clock's and never the timer's.
 */
import type { Channel, Music } from './schema';
import { parseToken, splitLine, type Drum } from './notes';

export interface NoteEvent {
  /** Row the note starts on (counted from the start of the track). */
  row: number;
  /** Rows until the next note or note-off on this channel (or the end of the track). Drums ignore it. */
  lenRows: number;
  midi?: number;
  drum?: Drum;
}

export interface CompiledChannel {
  def: Channel;
  events: NoteEvent[];
}

export interface CompiledTrack {
  id: string;
  loop: boolean;
  secPerRow: number;
  totalRows: number;
  /** The row a loop returns to. */
  loopStartRow: number;
  channels: CompiledChannel[];
  /** channel index -> events starting on each row, for the scheduler. */
  byRow: Map<number, { channel: number; event: NoteEvent }[]>;
}

export const secondsPerRow = (tempo: number, rowsPerBeat: number): number => 60 / (tempo * rowsPerBeat);

/** Flatten a validated track: patterns in `order` laid end to end, tokens turned into note events with lengths. */
export function compileTrack(m: Music): CompiledTrack {
  const totalRows = m.order.length * m.patternRows;
  const channels: CompiledChannel[] = m.channels.map((def) => {
    const drums = def.voice === 'noise';
    const marks: { row: number; midi?: number; drum?: Drum; off?: boolean }[] = [];
    m.order.forEach((pname, pi) => {
      const line = m.patterns[pname]?.[def.id];
      if (!line) return;
      splitLine(line).forEach((tok, i) => {
        const t = parseToken(tok, drums);
        const row = pi * m.patternRows + i;
        if (t?.kind === 'note') marks.push({ row, midi: t.midi + def.transpose });
        else if (t?.kind === 'drum') marks.push({ row, drum: t.drum });
        else if (t?.kind === 'off') marks.push({ row, off: true });
      });
    });
    const events: NoteEvent[] = [];
    marks.forEach((mk, i) => {
      if (mk.off) return;
      const end = i + 1 < marks.length ? marks[i + 1].row : totalRows;
      events.push({ row: mk.row, lenRows: Math.max(1, end - mk.row), ...(mk.midi !== undefined ? { midi: mk.midi } : {}), ...(mk.drum ? { drum: mk.drum } : {}) });
    });
    return { def, events };
  });
  const byRow = new Map<number, { channel: number; event: NoteEvent }[]>();
  channels.forEach((c, channel) => {
    for (const event of c.events) {
      const list = byRow.get(event.row);
      if (list) list.push({ channel, event });
      else byRow.set(event.row, [{ channel, event }]);
    }
  });
  return { id: m.id, loop: m.loop, secPerRow: secondsPerRow(m.tempo, m.rowsPerBeat), totalRows, loopStartRow: Math.min(m.loopStart, m.order.length - 1) * m.patternRows, channels, byRow };
}

/** One pass through the track, in seconds. */
export const trackSeconds = (t: CompiledTrack): number => t.totalRows * t.secPerRow;
/** The repeating part (from the loop point), in seconds. */
export const loopSeconds = (t: CompiledTrack): number => (t.totalRows - t.loopStartRow) * t.secPerRow;

/** The row after `row`: the next one, the loop point at the end of a looping track, or null at the end of a one-shot. */
export function nextRow(t: CompiledTrack, row: number): number | null {
  if (row + 1 < t.totalRows) return row + 1;
  return t.loop ? t.loopStartRow : null;
}

/** Where playback stands: the row to schedule next, and the audio time that row starts at. `row` null = finished. */
export interface Cursor {
  row: number | null;
  time: number;
}

export interface ScheduledNote {
  /** Audio time the note starts. */
  time: number;
  channel: number;
  event: NoteEvent;
  /** Seconds the note is held (length times the channel's gate). */
  seconds: number;
}

export const startCursor = (time: number): Cursor => ({ row: 0, time });

/** Every note starting before `horizon` (audio seconds), and the cursor after them. A finished track returns the cursor with row null. */
export function scheduleWindow(t: CompiledTrack, cursor: Cursor, horizon: number): { notes: ScheduledNote[]; cursor: Cursor } {
  const notes: ScheduledNote[] = [];
  let { row, time } = cursor;
  while (row !== null && time < horizon) {
    for (const { channel, event } of t.byRow.get(row) ?? []) {
      notes.push({ time, channel, event, seconds: event.lenRows * t.secPerRow * t.channels[channel].def.gate });
    }
    row = nextRow(t, row);
    time += t.secPerRow;
  }
  return { notes, cursor: { row, time } };
}
