/**
 * THE AUDIO ENGINE: one small service the scenes and the UI call (`audio.playMusic(id)`, `audio.playSfx('confirm')`).
 *
 * - **Safe everywhere.** Where WebAudio is missing (Node, old browsers) or switched off (automation such as the
 *   headless screenshot gate, which sets `navigator.webdriver`), every call is a quiet no-op, so nothing else has to check.
 * - **Notes or files.** A music track is either notes the engine plays itself or a sound file (`FileMusic`, Q-22) played through an audio
 *   element on the same music bus, so the volume setting and mute treat both alike.
 * - **After a gesture.** Browsers start an AudioContext suspended until the player touches the page. `installAutoUnlock`
 *   listens for the first press or key and resumes; music asked for before then starts the moment it can.
 * - **Timing by the audio clock.** A 40 ms timer tops up a short lookahead window with `scheduleWindow` (sequencer.ts);
 *   the notes themselves are timed by the audio clock, so a busy frame never makes the music stutter.
 */
import { MUSIC_GAIN, SFX_GAIN, type VolumeLevel } from './levels';
import { compileTrack, scheduleWindow, startCursor, trackSeconds, type CompiledTrack, type Cursor } from './sequencer';
import { isFileMusic, type AudioBank, type FileMusic } from './schema';
import { playDrum, playNote, playSfxPart } from './synth';

const LOOKAHEAD = 0.35;
const TICK_MS = 40;
const FADE = 0.35;
/** Effects that fire in rapid runs (the text box) are thinned to this gap, in seconds; the rest to 30 ms. */
const MIN_GAP: Record<string, number> = { blip: 0.07 };

type CtxCtor = new () => AudioContext;

/** The AudioContext constructor if WebAudio may be used here, else null. */
export function webAudioCtor(g: Record<string, unknown> = globalThis as unknown as Record<string, unknown>): CtxCtor | null {
  const ctor = (g.AudioContext ?? g.webkitAudioContext) as CtxCtor | undefined;
  if (!ctor) return null;
  const nav = g.navigator as { webdriver?: boolean } | undefined;
  const search = typeof g.location === 'object' && g.location ? String((g.location as { search?: string }).search ?? '') : '';
  // Automated browsers (the screenshot gate) stay silent and deterministic, unless a page asks with ?audio=1.
  if (nav?.webdriver && !/[?&]audio=1\b/.test(search)) return null;
  return ctor;
}

interface Player {
  track: CompiledTrack;
  cursor: Cursor;
  out: GainNode;
  /** Set when the player has been replaced or has finished: it schedules nothing more. */
  done: boolean;
  jingle: boolean;
}

/** A file track that is playing (an audio element routed through its own gain into the music bus). */
interface FilePlayer {
  id: string;
  el: HTMLAudioElement;
  out: GainNode;
  done: boolean;
}

/** How the engine turns a track's `file` name into a URL, and an audio element from it (the game gives the build's URLs; tests give fakes). */
export interface FileSupport {
  url: (file: string) => string | null;
  element: (url: string) => HTMLAudioElement;
}

export class AudioEngine {
  private files: FileSupport = { url: () => null, element: (u) => new Audio(u) };
  private fileMusic: FilePlayer | null = null;
  private ctor: CtxCtor | null;
  private ctx: AudioContext | null = null;
  private musicBus: GainNode | null = null;
  private sfxBus: GainNode | null = null;
  private bank: AudioBank = { music: {}, sfx: {} };
  private compiled = new Map<string, CompiledTrack>();
  private music: Player | null = null;
  private jingle: Player | null = null;
  private timer: ReturnType<typeof setInterval> | null = null;
  private unlocked = false;
  private hidden = false;
  private wantedMusic: string | null = null;
  private musicLevel: VolumeLevel = 'medium';
  private sfxLevel: VolumeLevel = 'medium';
  private lastSfx = new Map<string, number>();

  constructor(ctor: CtxCtor | null = webAudioCtor()) {
    this.ctor = ctor;
  }

  /** True when WebAudio is available here at all. */
  get supported(): boolean {
    return this.ctor !== null;
  }

  /** The track the game last asked for (null for none), whether or not it is audible yet. */
  get currentMusic(): string | null {
    return this.wantedMusic;
  }

  /** Tell the engine where a campaign's sound files are (the game's boot passes the build's URLs). */
  setFiles(files: Partial<FileSupport>): void {
    this.files = { ...this.files, ...files };
  }

  /** The id of the music that is playing now (notes or file), or null. */
  private playingId(): string | null {
    if (this.music && !this.music.done) return this.music.track.id;
    if (this.fileMusic && !this.fileMusic.done) return this.fileMusic.id;
    return null;
  }

  load(bank: AudioBank): void {
    this.bank = bank;
    this.compiled.clear();
  }

  setLevels(music: VolumeLevel, sfx: VolumeLevel): void {
    this.musicLevel = music;
    this.sfxLevel = sfx;
    if (this.musicBus && this.ctx) this.musicBus.gain.setTargetAtTime(MUSIC_GAIN[music], this.ctx.currentTime, 0.03);
    if (this.sfxBus && this.ctx) this.sfxBus.gain.setTargetAtTime(SFX_GAIN[sfx], this.ctx.currentTime, 0.03);
    this.reconcile();
  }

  /** Call from a user gesture (a press, a key). Creates the context on first use and resumes it. */
  unlock(): void {
    if (!this.ctor) return;
    this.unlocked = true;
    if (!this.ctx) this.build();
    if (!this.hidden) void this.ctx?.resume().then(() => this.reconcile(), () => undefined);
    this.reconcile();
  }

  /**
   * The page went out of sight (another app or tab, the screen locked) or came back (note 58). While hidden, everything
   * is silent: the context is suspended, so the music's clock stops, and a sound file is paused. It all picks up where it
   * left off when the page is seen again.
   */
  setHidden(hidden: boolean): void {
    if (hidden === this.hidden) return;
    this.hidden = hidden;
    const file = this.fileMusic && !this.fileMusic.done ? this.fileMusic : null;
    if (hidden) {
      void this.ctx?.suspend?.().catch(() => undefined);
      file?.el.pause();
      return;
    }
    if (!this.unlocked) return;
    void this.ctx?.resume().then(() => this.reconcile(), () => undefined);
    if (file) void file.el.play().catch(() => undefined);
  }

  /** Follow the page's visibility (the game's boot installs this). */
  installVisibilityPause(doc: Pick<Document, 'addEventListener' | 'visibilityState'> = document): void {
    doc.addEventListener('visibilitychange', () => this.setHidden(doc.visibilityState === 'hidden'));
  }

  /**
   * Unlock on the page's gestures, wherever they land, until the sound is actually running. A phone lets a page start
   * sound only when a touch ends (touchend, pointerup, click), never when it starts (pointerdown), so a resume on the
   * first touch's pointerdown is refused. Giving up after that first event left phones silent until the page was hidden
   * and shown again.
   */
  installAutoUnlock(target: Pick<Window, 'addEventListener' | 'removeEventListener'> = window): void {
    if (!this.ctor) return;
    const events = ['pointerdown', 'pointerup', 'touchend', 'click', 'keydown'] as const;
    const stop = (): void => {
      for (const e of events) target.removeEventListener(e, go, true);
    };
    const go = (): void => {
      this.unlock();
      if (!this.ctor || this.audible()) return stop();
      void this.ctx?.resume().then(() => this.audible() && stop(), () => undefined);
    };
    for (const e of events) target.addEventListener(e, go, true);
  }

  /** Switch the background music. The same track already playing is left alone; null stops it. */
  playMusic(id: string | null): void {
    if (id === null) return this.stopMusic();
    if (id === this.wantedMusic && this.playingId() === id) return;
    this.wantedMusic = id;
    this.reconcile();
  }

  stopMusic(): void {
    this.wantedMusic = null;
    this.reconcile();
  }

  /** A one-shot (victory, level up): the music dips under it and comes back after. */
  playJingle(id: string): void {
    const ctx = this.ctx;
    const track = this.track(id);
    if (!ctx || !this.musicBus || !track || this.musicLevel === 'off' || !this.audible()) return;
    if (this.jingle) this.retire(this.jingle, 0.05);
    const out = ctx.createGain();
    out.connect(this.musicBus);
    this.jingle = { track, cursor: startCursor(ctx.currentTime + 0.03), out, done: false, jingle: true };
    this.duck(trackSeconds(track) + 0.3);
    this.ensureTimer();
  }

  playSfx(id: string): void {
    const ctx = this.ctx;
    const def = this.bank.sfx[id];
    if (!ctx || !this.sfxBus || !def || this.sfxLevel === 'off' || !this.audible()) return;
    const now = ctx.currentTime;
    if (now - (this.lastSfx.get(id) ?? -1) < (MIN_GAP[id] ?? 0.03)) return;
    this.lastSfx.set(id, now);
    for (const p of def.parts) playSfxPart(ctx, this.sfxBus, p, now + 0.005);
  }

  // ------------------------------------------------------------------ internals

  private audible(): boolean {
    return !!this.ctx && this.ctx.state === 'running';
  }

  private build(): void {
    if (!this.ctor) return;
    try {
      const ctx = new this.ctor();
      const master = ctx.createDynamicsCompressor();
      master.threshold.value = -14;
      master.ratio.value = 4;
      master.connect(ctx.destination);
      const musicBus = ctx.createGain();
      musicBus.gain.value = MUSIC_GAIN[this.musicLevel];
      musicBus.connect(master);
      const sfxBus = ctx.createGain();
      sfxBus.gain.value = SFX_GAIN[this.sfxLevel];
      sfxBus.connect(master);
      Object.assign(this, { ctx, musicBus, sfxBus });
    } catch {
      this.ctor = null; // WebAudio refused: stay silent for good
    }
  }

  private track(id: string): CompiledTrack | null {
    let t = this.compiled.get(id);
    if (!t) {
      const m = this.bank.music[id];
      if (!m || isFileMusic(m)) return null;
      this.compiled.set(id, (t = compileTrack(m)));
    }
    return t;
  }

  /** Make what is playing match what the game wants (the wanted track, audible only when unlocked and not off). */
  private reconcile(): void {
    const ctx = this.ctx;
    if (!ctx || !this.musicBus || !this.unlocked) return;
    const want = this.musicLevel === 'off' || !this.audible() ? null : this.wantedMusic;
    if (this.playingId() === want) return;
    if (this.music && !this.music.done) this.retire(this.music, FADE);
    this.music = null;
    this.retireFile(FADE);
    const def = want ? this.bank.music[want] : undefined;
    if (def && isFileMusic(def)) return this.startFile(def);
    const track = want ? this.track(want) : null;
    if (!track) return;
    const out = ctx.createGain();
    out.gain.setValueAtTime(0, ctx.currentTime);
    out.gain.linearRampToValueAtTime(1, ctx.currentTime + 0.1);
    out.connect(this.musicBus);
    this.music = { track, cursor: startCursor(ctx.currentTime + 0.05), out, done: false, jingle: false };
    this.ensureTimer();
  }

  private startFile(def: FileMusic): void {
    const ctx = this.ctx;
    const url = this.files.url(def.file);
    if (!ctx || !this.musicBus || !url) return;
    try {
      const el = this.files.element(url);
      el.loop = def.loop;
      const out = ctx.createGain();
      out.gain.setValueAtTime(0, ctx.currentTime);
      out.gain.linearRampToValueAtTime(1, ctx.currentTime + 0.4);
      ctx.createMediaElementSource(el).connect(out);
      out.connect(this.musicBus);
      this.fileMusic = { id: def.id, el, out, done: false };
      void el.play().catch(() => undefined);
    } catch {
      this.fileMusic = null; // a file that will not play stays silent
    }
  }

  private retireFile(fade: number): void {
    const p = this.fileMusic;
    this.fileMusic = null;
    const ctx = this.ctx;
    if (!p || !ctx) return;
    p.done = true;
    p.out.gain.cancelScheduledValues(ctx.currentTime);
    p.out.gain.setValueAtTime(p.out.gain.value, ctx.currentTime);
    p.out.gain.linearRampToValueAtTime(0, ctx.currentTime + fade);
    setTimeout(() => {
      p.el.pause();
      p.out.disconnect();
    }, (fade + 0.2) * 1000);
  }

  private retire(p: Player, fade: number): void {
    p.done = true;
    const ctx = this.ctx;
    if (!ctx) return;
    p.out.gain.cancelScheduledValues(ctx.currentTime);
    p.out.gain.setValueAtTime(p.out.gain.value, ctx.currentTime);
    p.out.gain.linearRampToValueAtTime(0, ctx.currentTime + fade);
    setTimeout(() => p.out.disconnect(), (fade + 1.5) * 1000);
  }

  /** Dip the music under a jingle for `seconds`. */
  private duck(seconds: number): void {
    const ctx = this.ctx;
    const cur = this.music && !this.music.done ? this.music : this.fileMusic;
    if (!ctx || !cur) return;
    const g = cur.out.gain;
    const now = ctx.currentTime;
    g.cancelScheduledValues(now);
    g.setValueAtTime(g.value, now);
    g.linearRampToValueAtTime(0.12, now + 0.08);
    g.setValueAtTime(0.12, now + seconds);
    g.linearRampToValueAtTime(1, now + seconds + 0.6);
  }

  private ensureTimer(): void {
    if (this.timer) return;
    this.timer = setInterval(() => this.pump(), TICK_MS);
    this.pump();
  }

  private pump(): void {
    const ctx = this.ctx;
    if (!ctx) return;
    for (const p of [this.music, this.jingle]) {
      if (!p || p.done) continue;
      const { notes, cursor } = scheduleWindow(p.track, p.cursor, ctx.currentTime + LOOKAHEAD);
      p.cursor = cursor;
      for (const n of notes) {
        const ch = p.track.channels[n.channel].def;
        if (n.event.drum) playDrum(ctx, p.out, n.event.drum, n.time, ch.volume);
        else if (n.event.midi !== undefined) playNote(ctx, p.out, ch, n.event.midi, n.time, n.seconds);
      }
      if (cursor.row === null && cursor.time < ctx.currentTime) p.done = true; // a one-shot that has finished
    }
    if (!(this.music && !this.music.done) && !(this.jingle && !this.jingle.done)) {
      if (this.timer) clearInterval(this.timer);
      this.timer = null;
    }
  }
}

/** The running game's audio. */
export const audio = new AudioEngine();
