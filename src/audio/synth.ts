/**
 * THE VOICES: a small 16-bit-spirit chiptune synth on WebAudio, with no samples. Everything is an oscillator or a
 * burst of noise: pulse waves (duty cycles via PeriodicWave), triangle, a saw or two-operator FM bass, and drums
 * made of sweeps and filtered noise. Each function schedules one sound at an audio time on any BaseAudioContext, so
 * the same code plays live and renders offline (the audio.html review page and the QA check use OfflineAudioContext).
 */
import { midiToHz, pitchToHz, type Drum } from './notes';
import type { Channel, SfxPart } from './schema';

const pulseCache = new WeakMap<BaseAudioContext, Map<number, PeriodicWave>>();

/** A band-limited pulse wave of the given duty (fraction of the cycle that is high). */
function pulseWave(ctx: BaseAudioContext, duty: number): PeriodicWave {
  let m = pulseCache.get(ctx);
  if (!m) pulseCache.set(ctx, (m = new Map()));
  const key = Math.round(duty * 1000);
  let w = m.get(key);
  if (!w) {
    const N = 48;
    const real = new Float32Array(N + 1);
    const imag = new Float32Array(N + 1);
    for (let n = 1; n <= N; n++) real[n] = (2 / (n * Math.PI)) * Math.sin(n * Math.PI * duty);
    w = ctx.createPeriodicWave(real, imag, { disableNormalization: false });
    m.set(key, w);
  }
  return w;
}

const noiseCache = new WeakMap<BaseAudioContext, AudioBuffer>();

/** A second of white noise, looped by the sources that use it. */
function noiseBuffer(ctx: BaseAudioContext): AudioBuffer {
  let b = noiseCache.get(ctx);
  if (!b) {
    b = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
    const d = b.getChannelData(0);
    let seed = 0x2545f491; // fixed: a track sounds the same every time
    for (let i = 0; i < d.length; i++) {
      seed = (Math.imul(seed, 1664525) + 1013904223) | 0;
      d[i] = ((seed >>> 8) / 0x800000) - 1;
    }
    noiseCache.set(ctx, b);
  }
  return b;
}

function noiseSource(ctx: BaseAudioContext, t: number, dur: number): AudioBufferSourceNode {
  const src = ctx.createBufferSource();
  src.buffer = noiseBuffer(ctx);
  src.loop = true;
  src.start(t, (t * 7.31) % 0.9);
  src.stop(t + dur);
  return src;
}

const DEFAULT_ENV: Record<Channel['voice'], { a: number; d: number; s: number; r: number }> = {
  pulse: { a: 0.004, d: 0.1, s: 0.65, r: 0.05 },
  triangle: { a: 0.006, d: 0.02, s: 1, r: 0.05 },
  saw: { a: 0.004, d: 0.12, s: 0.6, r: 0.05 },
  fm: { a: 0.003, d: 0.14, s: 0.5, r: 0.06 },
  noise: { a: 0.001, d: 0.05, s: 0.5, r: 0.02 },
};

/** Attack, decay to sustain, hold to `t + dur`, release. Returns the time the sound has fully faded. */
function envelope(g: GainNode, t: number, dur: number, peak: number, e: { a: number; d: number; s: number; r: number }): number {
  const p = g.gain;
  const a = Math.min(e.a, dur);
  p.setValueAtTime(0, t);
  p.linearRampToValueAtTime(peak, t + a);
  const dEnd = Math.min(t + a + e.d, t + dur);
  const level = peak * (1 - (1 - e.s) * (e.d > 0 ? (dEnd - t - a) / e.d : 1));
  p.linearRampToValueAtTime(level, dEnd);
  p.setValueAtTime(level, t + dur);
  p.linearRampToValueAtTime(0, t + dur + e.r);
  return t + dur + e.r;
}

/** One tonal note of a channel (pulse, triangle, saw or fm), starting at audio time `t` and held `dur` seconds. */
export function playNote(ctx: BaseAudioContext, dest: AudioNode, ch: Channel, midi: number, t: number, dur: number): void {
  const hz = midiToHz(midi);
  const g = ctx.createGain();
  g.connect(dest);
  const end = envelope(g, t, dur, ch.volume, { ...DEFAULT_ENV[ch.voice], ...ch.envelope });
  const stopAt = end + 0.02;
  const osc = ctx.createOscillator();
  if (ch.voice === 'pulse') osc.setPeriodicWave(pulseWave(ctx, ch.duty));
  else if (ch.voice === 'triangle') osc.type = 'triangle';
  else if (ch.voice === 'saw') osc.type = 'sawtooth';
  else osc.type = 'sine';
  osc.frequency.setValueAtTime(hz, t);
  if (ch.voice === 'saw') {
    // A touch of low-pass takes the fizz off a bare saw, like the old chips' output stage.
    const lp = ctx.createBiquadFilter();
    lp.type = 'lowpass';
    lp.frequency.setValueAtTime(Math.min(8000, hz * 7), t);
    osc.connect(lp).connect(g);
  } else osc.connect(g);
  osc.start(t);
  osc.stop(stopAt);

  if (ch.voice === 'fm') {
    const mod = ctx.createOscillator();
    mod.frequency.setValueAtTime(hz * ch.ratio, t);
    const mg = ctx.createGain();
    const depth = hz * ch.index;
    mg.gain.setValueAtTime(depth, t);
    mg.gain.exponentialRampToValueAtTime(Math.max(1, depth * 0.25), t + Math.min(0.25, dur));
    mod.connect(mg).connect(osc.frequency);
    mod.start(t);
    mod.stop(stopAt);
  }
  const v = ch.vibrato;
  if (v && v.depth > 0) {
    const lfo = ctx.createOscillator();
    lfo.frequency.setValueAtTime(v.rate, t);
    const lg = ctx.createGain();
    lg.gain.setValueAtTime(0, t);
    lg.gain.setValueAtTime(0, t + v.delay);
    lg.gain.linearRampToValueAtTime(v.depth, t + v.delay + 0.2);
    lfo.connect(lg).connect(osc.detune);
    lfo.start(t);
    lfo.stop(stopAt);
  }
}

/** One drum hit (the noise channel's voices). */
export function playDrum(ctx: BaseAudioContext, dest: AudioNode, drum: Drum, t: number, volume: number): void {
  const g = ctx.createGain();
  g.connect(dest);
  const burst = (dur: number, peak: number, hp: number, lp?: number) => {
    const src = noiseSource(ctx, t, dur + 0.02);
    const hf = ctx.createBiquadFilter();
    hf.type = 'highpass';
    hf.frequency.value = hp;
    let node: AudioNode = src.connect(hf);
    if (lp) {
      const lf = ctx.createBiquadFilter();
      lf.type = 'lowpass';
      lf.frequency.value = lp;
      node = node.connect(lf);
    }
    const eg = ctx.createGain();
    eg.gain.setValueAtTime(peak, t);
    eg.gain.exponentialRampToValueAtTime(0.001, t + dur);
    node.connect(eg).connect(g);
  };
  const thump = (f0: number, f1: number, dur: number, peak: number, type: OscillatorType = 'sine') => {
    const o = ctx.createOscillator();
    o.type = type;
    o.frequency.setValueAtTime(f0, t);
    o.frequency.exponentialRampToValueAtTime(f1, t + dur * 0.8);
    const eg = ctx.createGain();
    eg.gain.setValueAtTime(peak, t);
    eg.gain.exponentialRampToValueAtTime(0.001, t + dur);
    o.connect(eg).connect(g);
    o.start(t);
    o.stop(t + dur + 0.02);
  };
  g.gain.value = volume;
  switch (drum) {
    case 'kick':
      thump(150, 42, 0.18, 1);
      break;
    case 'snare':
      burst(0.14, 0.8, 1400);
      thump(220, 130, 0.07, 0.35, 'triangle');
      break;
    case 'hat':
      burst(0.04, 0.45, 7000);
      break;
    case 'openHat':
      burst(0.2, 0.4, 6500);
      break;
    case 'tom':
      thump(190, 80, 0.2, 0.9);
      break;
  }
}

/** One part of a sound effect, starting at `t0 + part.at`. */
export function playSfxPart(ctx: BaseAudioContext, dest: AudioNode, p: SfxPart, t0: number): void {
  const t = t0 + p.at;
  const g = ctx.createGain();
  g.connect(dest);
  g.gain.setValueAtTime(0, t);
  g.gain.linearRampToValueAtTime(p.volume, t + Math.min(p.attack, p.dur));
  g.gain.exponentialRampToValueAtTime(0.0008, t + p.dur);
  if (p.wave === 'noise') {
    let node: AudioNode = noiseSource(ctx, t, p.dur + 0.02);
    for (const [type, f] of [['highpass', p.highpass], ['lowpass', p.lowpass]] as const) {
      if (f === undefined) continue;
      const bf = ctx.createBiquadFilter();
      bf.type = type;
      bf.frequency.value = f;
      node = node.connect(bf);
    }
    node.connect(g);
    return;
  }
  const f0 = pitchToHz(p.from ?? 440) ?? 440;
  const f1 = p.to !== undefined ? (pitchToHz(p.to) ?? f0) : f0;
  const osc = ctx.createOscillator();
  if (p.wave === 'pulse') osc.setPeriodicWave(pulseWave(ctx, p.duty));
  else osc.type = p.wave === 'saw' ? 'sawtooth' : p.wave;
  osc.frequency.setValueAtTime(f0, t);
  if (f1 !== f0) osc.frequency.exponentialRampToValueAtTime(f1, t + p.dur);
  osc.connect(g);
  osc.start(t);
  osc.stop(t + p.dur + 0.02);
}
