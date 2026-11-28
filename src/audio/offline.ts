/**
 * Render a track or an effect to samples with an OfflineAudioContext: the review page's level meter, and the way
 * a machine with no speakers (CI, a headless browser) can still check that a track makes sound and does not clip.
 */
import type { Music, SfxDef } from './schema';
import { compileTrack, scheduleWindow, startCursor, trackSeconds } from './sequencer';
import { playDrum, playNote, playSfxPart } from './synth';

export interface RenderStats {
  seconds: number;
  /** Highest absolute sample value (1 = full scale). */
  peak: number;
  rms: number;
  /** Fraction of 50 ms windows that are near silent (a gap or a dead channel shows up here). */
  silentShare: number;
}

export function statsOf(data: Float32Array, sampleRate: number): RenderStats {
  let peak = 0;
  let sum = 0;
  for (const v of data) {
    const a = Math.abs(v);
    if (a > peak) peak = a;
    sum += v * v;
  }
  const win = Math.max(1, Math.floor(sampleRate * 0.05));
  let silent = 0;
  let n = 0;
  for (let i = 0; i + win <= data.length; i += win, n++) {
    let m = 0;
    for (let j = i; j < i + win; j++) m = Math.max(m, Math.abs(data[j]));
    if (m < 0.002) silent++;
  }
  return { seconds: data.length / sampleRate, peak, rms: Math.sqrt(sum / Math.max(1, data.length)), silentShare: n ? silent / n : 1 };
}

/** One pass of the track (a looping track's tail rings out for `tail` seconds). Plays through a compressor like the engine's bus. */
export async function renderTrack(m: Music, tail = 1, sampleRate = 44100): Promise<{ stats: RenderStats; data: Float32Array }> {
  const t = compileTrack(m);
  const secs = trackSeconds(t) + tail;
  const ctx = new OfflineAudioContext(1, Math.ceil(secs * sampleRate), sampleRate);
  const comp = ctx.createDynamicsCompressor();
  comp.threshold.value = -14;
  comp.ratio.value = 4;
  comp.connect(ctx.destination);
  const bus = ctx.createGain();
  bus.gain.value = 0.7;
  bus.connect(comp);
  const { notes } = scheduleWindow({ ...t, loop: false }, startCursor(0), secs);
  for (const n of notes) {
    const ch = t.channels[n.channel].def;
    if (n.event.drum) playDrum(ctx, bus, n.event.drum, n.time, ch.volume);
    else if (n.event.midi !== undefined) playNote(ctx, bus, ch, n.event.midi, n.time, n.seconds);
  }
  const buf = await ctx.startRendering();
  const data = buf.getChannelData(0);
  return { stats: statsOf(data, sampleRate), data };
}

export async function renderSfx(def: SfxDef, sampleRate = 44100): Promise<RenderStats> {
  const secs = Math.max(...def.parts.map((p) => p.at + p.dur)) + 0.1;
  const ctx = new OfflineAudioContext(1, Math.ceil(secs * sampleRate), sampleRate);
  const bus = ctx.createGain();
  bus.gain.value = 1;
  bus.connect(ctx.destination);
  for (const p of def.parts) playSfxPart(ctx, bus, p, 0);
  const buf = await ctx.startRendering();
  return statsOf(buf.getChannelData(0), sampleRate);
}
