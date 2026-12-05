import { describe, expect, it } from 'vitest';
import { compileTestCampaign, testCampaignFiles } from '../campaign/testing';
import { compileCampaign } from '../campaign/compile';
import { AudioEngine, webAudioCtor } from './engine';
import { cycleVolume, MUSIC_GAIN, SFX_GAIN, VOLUME_LEVELS } from './levels';
import { midiToHz, noteToMidi, parseToken, splitLine } from './notes';
import { AnyMusicSchema, FileMusicSchema, MusicSchema, SfxFileSchema, SFX_EVENTS, isFileMusic, type Music, type MusicInput } from './schema';
import { compileTrack, loopSeconds, nextRow, scheduleWindow, secondsPerRow, startCursor, trackSeconds } from './sequencer';

const base = (over: Partial<MusicInput> = {}): MusicInput => ({
  id: 't',
  name: 'T',
  tempo: 120,
  rowsPerBeat: 2,
  patternRows: 4,
  channels: [{ id: 'lead', voice: 'pulse' }, { id: 'drums', voice: 'noise' }],
  patterns: { A: { lead: 'C4 . E4 --', drums: 'k . s .' }, B: { lead: 'G4 . . .' } },
  order: ['A', 'B'],
  ...over,
});
const parse = (m: MusicInput) => MusicSchema.parse(m);

describe('tracker tokens', () => {
  it('reads note names, accidentals and octaves (C4 is MIDI 60, A4 is 440 Hz)', () => {
    expect(noteToMidi('C4')).toBe(60);
    expect(noteToMidi('F#3')).toBe(54);
    expect(noteToMidi('Bb2')).toBe(46);
    expect(noteToMidi('H4')).toBeNull();
    expect(noteToMidi('C')).toBeNull();
    expect(midiToHz(69)).toBeCloseTo(440, 6);
    expect(midiToHz(57)).toBeCloseTo(220, 6);
  });
  it('knows holds, offs and drums, and rejects the wrong kind for the channel', () => {
    expect(parseToken('.', false)).toEqual({ kind: 'hold' });
    expect(parseToken('--', true)).toEqual({ kind: 'off' });
    expect(parseToken('k', true)).toEqual({ kind: 'drum', drum: 'kick' });
    expect(parseToken('k', false)).toBeNull();
    expect(parseToken('C4', true)).toBeNull();
    expect(splitLine(' C4 . | E4  --  ')).toEqual(['C4', '.', 'E4', '--']);
  });
});

describe('the music schema', () => {
  it('accepts a good track and fills the defaults', () => {
    const m = parse(base());
    expect(m.loop).toBe(true);
    expect(m.loopStart).toBe(0);
    expect(m.channels[0].gate).toBe(0.9);
  });
  it('rejects bad notes, drums on a tonal channel, long lines, unknown channels and patterns, and a loopStart past the end', () => {
    const bad = (m: MusicInput) => MusicSchema.safeParse(m).success;
    expect(bad(base({ patterns: { A: { lead: 'C4 . H9 .' }, B: {} } }))).toBe(false);
    expect(bad(base({ patterns: { A: { lead: 'k . . .' }, B: {} } }))).toBe(false);
    expect(bad(base({ patterns: { A: { drums: 'C4 . . .' }, B: {} } }))).toBe(false);
    expect(bad(base({ patterns: { A: { lead: 'C4 . . . .' }, B: {} } }))).toBe(false);
    expect(bad(base({ patterns: { A: { ghost: 'C4 . . .' }, B: {} } }))).toBe(false);
    expect(bad(base({ order: ['A', 'Z'] }))).toBe(false);
    expect(bad(base({ loopStart: 2 }))).toBe(false);
    expect(bad(base({ tempo: 5 }))).toBe(false);
    expect(bad({ ...base(), extra: 1 } as MusicInput)).toBe(false);
  });
  it('checks sound effects: a pitched part needs a start pitch, and pitches must be notes or Hz', () => {
    const ok = { sfx: { a: { parts: [{ wave: 'pulse', from: 'C5', dur: 0.1 }, { wave: 'noise', dur: 0.1 }] } } };
    expect(SfxFileSchema.safeParse(ok).success).toBe(true);
    expect(SfxFileSchema.safeParse({ sfx: { a: { parts: [{ wave: 'pulse', dur: 0.1 }] } } }).success).toBe(false);
    expect(SfxFileSchema.safeParse({ sfx: { a: { parts: [{ wave: 'pulse', from: 'H5', dur: 0.1 }] } } }).success).toBe(false);
    expect(SfxFileSchema.safeParse({ sfx: { a: { parts: [{ wave: 'sine', from: 440, to: 220, dur: 0.1 }] } } }).success).toBe(true);
  });
});

describe('the sequencer', () => {
  it('times a row from the tempo and rows per beat', () => {
    expect(secondsPerRow(120, 2)).toBeCloseTo(0.25, 9);
    expect(secondsPerRow(60, 4)).toBeCloseTo(0.25, 9);
  });
  it('flattens patterns in order, with note lengths running to the next note or off', () => {
    const t = compileTrack(parse(base()));
    expect(t.totalRows).toBe(8);
    const lead = t.channels[0].events;
    expect(lead.map((e) => [e.row, e.midi, e.lenRows])).toEqual([[0, 60, 2], [2, 64, 1], [4, 67, 4]]); // B's G4 holds to the end
    expect(t.channels[1].events.map((e) => [e.row, e.drum])).toEqual([[0, 'kick'], [2, 'snare']]);
    expect(trackSeconds(t)).toBeCloseTo(2, 9);
  });
  it('schedules only the notes inside the window, at exact audio times', () => {
    const t = compileTrack(parse(base()));
    const w = scheduleWindow(t, startCursor(10), 10.6);
    expect(w.notes.map((n) => [n.channel, +(n.time - 10).toFixed(3)])).toEqual([[0, 0], [1, 0], [0, 0.5], [1, 0.5]]);
    expect(w.cursor.row).toBe(3); // rows 0,1,2 started before 10.6 (rows are 0.25 s)
    expect(w.cursor.time).toBeCloseTo(10.75, 9);
    const w2 = scheduleWindow(t, w.cursor, 11);
    expect(w2.notes).toEqual([]); // rows 3 (an off) has no events
    expect(w2.cursor.row).toBe(4);
  });
  it('applies the gate to the held length', () => {
    const t = compileTrack(parse(base({ channels: [{ id: 'lead', voice: 'pulse', gate: 0.5 }, { id: 'drums', voice: 'noise' }] })));
    const n = scheduleWindow(t, startCursor(0), 0.1).notes.find((x) => x.channel === 0)!;
    expect(n.seconds).toBeCloseTo(2 * 0.25 * 0.5, 9);
  });
  it('loops back to the loop point, and a one-shot ends', () => {
    const t = compileTrack(parse(base({ loopStart: 1 })));
    expect(nextRow(t, 6)).toBe(7);
    expect(nextRow(t, 7)).toBe(4); // pattern B starts at row 4
    expect(loopSeconds(t)).toBeCloseTo(1, 9);
    const once = compileTrack(parse(base({ loop: false })));
    expect(nextRow(once, 7)).toBeNull();
    const w = scheduleWindow(once, startCursor(0), 100);
    expect(w.cursor.row).toBeNull();
    expect(w.notes.filter((n) => n.channel === 0)).toHaveLength(3); // exactly one pass
  });
  it('keeps a looping window seamless: the same notes, one loop length apart, on the same grid', () => {
    const t = compileTrack(parse(base()));
    const len = trackSeconds(t);
    const all = scheduleWindow(t, startCursor(0), len * 3 - 0.01).notes;
    const first = all.filter((n) => n.time < len - 1e-9);
    const second = all.filter((n) => n.time >= len - 1e-9 && n.time < 2 * len - 1e-9);
    expect(second.map((n) => [n.channel, n.event.row, +(n.time - len).toFixed(6)])).toEqual(first.map((n) => [n.channel, n.event.row, +n.time.toFixed(6)]));
  });
  it('transposes by the channel setting', () => {
    const t = compileTrack(parse(base({ channels: [{ id: 'lead', voice: 'pulse', transpose: 12 }, { id: 'drums', voice: 'noise' }] })));
    expect(t.channels[0].events[0].midi).toBe(72);
  });
});

describe('volume levels', () => {
  it('has four levels, cycling both ways, rising in gain', () => {
    expect(VOLUME_LEVELS).toEqual(['off', 'low', 'medium', 'high']);
    expect(cycleVolume('high')).toBe('off');
    expect(cycleVolume('off', -1)).toBe('high');
    for (const g of [MUSIC_GAIN, SFX_GAIN]) expect(VOLUME_LEVELS.map((l) => g[l])).toEqual([...VOLUME_LEVELS.map((l) => g[l])].sort((a, b) => a - b));
    expect(MUSIC_GAIN.off).toBe(0);
  });
});

describe('the audio engine without WebAudio', () => {
  it('is a quiet no-op where there is no AudioContext (Node, headless automation)', () => {
    const e = new AudioEngine(null);
    expect(e.supported).toBe(false);
    expect(() => {
      e.load({ music: {}, sfx: {} });
      e.setLevels('high', 'low');
      e.unlock();
      e.installAutoUnlock({ addEventListener() {}, removeEventListener() {} });
      e.playMusic('anything');
      e.playJingle('anything');
      e.playSfx('confirm');
      e.stopMusic();
    }).not.toThrow();
  });
  it('is off in automated browsers unless a page asks with ?audio=1', () => {
    class Ctx {}
    const g = (webdriver: boolean, search = '') => ({ AudioContext: Ctx, navigator: { webdriver }, location: { search } });
    expect(webAudioCtor(g(false))).toBe(Ctx);
    expect(webAudioCtor(g(true))).toBeNull();
    expect(webAudioCtor(g(true, '?audio=1'))).toBe(Ctx);
    expect(webAudioCtor({})).toBeNull();
  });
  it('remembers the music it was asked for until it can play', () => {
    const e = new AudioEngine(null);
    e.playMusic('x');
    expect(e.currentMusic).toBe('x');
    e.stopMusic();
    expect(e.currentMusic).toBeNull();
  });
});

describe("Ishetar's audio content", () => {
  const c = compileTestCampaign('ishetar');
  const tracks = Object.values(c.audio.music).filter((m): m is Music => !isFileMusic(m)); // the sound files have no notes to time

  it('has the drafted tracks and every sound effect the game asks for', () => {
    expect(Object.keys(c.audio.music).sort()).toEqual(['battle', 'coast-road', 'great-pike-release', 'hag-battle', 'ishetar-town', 'level-up', 'lily-dungeon', 'maple', 'overland', 'red-vale', 'restful-lily', 'title-screen', 'town', 'vegepygmy-village', 'vessan', 'victory']);
    expect(c.audio.music['title-screen']).toMatchObject({ file: 'title_screen.mp3', loop: true }); // the user's original music (D-152)
    expect(c.audio.music.town).toMatchObject({ file: 'town.mp3' });
    for (const e of SFX_EVENTS) expect(c.audio.sfx[e], `sfx ${e}`).toBeDefined();
  });
  it('keeps every looping theme between 20 and 40 seconds, and jingles short', () => {
    for (const m of tracks) {
      const s = trackSeconds(compileTrack(m));
      if (m.loop) expect(s, m.id).toBeGreaterThanOrEqual(20), expect(s, m.id).toBeLessThanOrEqual(40);
      else expect(s, m.id).toBeLessThan(8);
    }
  });
  it('names tracks that exist: the title and jingles, every map and every encounter', () => {
    const ids = new Set(Object.keys(c.audio.music));
    for (const id of Object.values(c.manifest.music ?? {})) expect(ids.has(id)).toBe(true);
    expect(c.manifest.music?.title).toBeDefined();
    for (const e of Object.values(c.encounters)) expect(e.music, `encounter ${e.id}`).toBeDefined();
    expect(c.maps['ishetar-town'].music).toBeDefined();
    expect(c.maps['shrine-road'].music).toBeDefined();
  });
  it('fails the compile when a map, an encounter or the manifest names a missing track', () => {
    const files = structuredClone(testCampaignFiles('ishetar')) as Record<string, Record<string, unknown>>;
    files['maps/ishetar-town.json'].music = 'nope';
    files['encounters/south-gate.json'].music = 'nada';
    (files['campaign.json'].music as Record<string, string>).title = 'zip';
    const r = compileCampaign('ishetar', files, files['art/catalog.json']);
    expect(r.errors.join('\n')).toMatch(/ishetar-town.json music: unknown music track "nope"/);
    expect(r.errors.join('\n')).toMatch(/south-gate.json music: unknown music track "nada"/);
    expect(r.errors.join('\n')).toMatch(/music.title: unknown music track "zip"/);
  });
  it('rejects a track whose id does not match its file name, and unknown audio files', () => {
    const files = structuredClone(testCampaignFiles('ishetar')) as Record<string, unknown>;
    files['audio/music/other.json'] = files['audio/music/maple.json'];
    files['audio/notes.json'] = {};
    const r = compileCampaign('ishetar', files, files['art/catalog.json']).errors.join('\n');
    expect(r).toMatch(/other.json: id "maple" must match the file name/);
    expect(r).toMatch(/audio\/notes.json: unknown audio file/);
  });
  it('the slice campaign has no audio and still compiles', () => {
    const s = compileTestCampaign('slice');
    expect(s.audio).toEqual({ music: {}, sfx: {} });
  });
});

describe('music that is a sound file (D-152)', () => {
  it('checks a file track: an id, a name and a sound file name; either kind validates as music', () => {
    expect(FileMusicSchema.parse({ id: 'town', name: 'Town', file: 'town.mp3' })).toMatchObject({ loop: true });
    expect(FileMusicSchema.safeParse({ id: 'town', name: 'Town', file: '../town.exe' }).success).toBe(false);
    expect(FileMusicSchema.safeParse({ id: 'town', name: 'Town', file: 'town.mp3', tempo: 90 }).success).toBe(false);
    expect(AnyMusicSchema.safeParse({ id: 'town', name: 'Town', file: 'town.mp3' }).success).toBe(true);
    expect(AnyMusicSchema.safeParse(base()).success).toBe(true);
  });

  /** A minimal fake of the bits of WebAudio the engine touches, enough to see a file track start, route through the music bus and stop. */
  function fakeAudio() {
    const log: string[] = [];
    const ctxCalls: string[] = [];
    const param = () => ({ value: 1, setValueAtTime: () => undefined, linearRampToValueAtTime: () => undefined, cancelScheduledValues: () => undefined, setTargetAtTime: () => undefined });
    const node = () => ({ connect: () => undefined, disconnect: () => undefined, gain: param(), threshold: param(), ratio: param() });
    class Ctx {
      state = 'running';
      currentTime = 0;
      destination = {};
      createDynamicsCompressor = node;
      createGain = node;
      createMediaElementSource = (el: { src: string }) => {
        log.push(`route ${el.src}`);
        return node();
      };
      resume = () => (ctxCalls.push('resume'), Promise.resolve());
      suspend = () => (ctxCalls.push('suspend'), Promise.resolve());
    }
    const element = (url: string) => {
      const el = { src: url, loop: false, play: () => (log.push(`play ${url} loop=${el.loop}`), Promise.resolve()), pause: () => void log.push(`pause ${url}`) };
      return el as unknown as HTMLAudioElement;
    }
    return { Ctx: Ctx as unknown as new () => AudioContext, element, log, ctxCalls };
  }

  it('plays a file track through the music bus, loops it, and keeps it going when it is asked for again', () => {
    const { Ctx, element, log } = fakeAudio();
    const e = new AudioEngine(Ctx);
    e.setFiles({ url: (f) => `/sound/${f}`, element });
    e.load({ music: { town: { id: 'town', name: 'Town', file: 'town.mp3', loop: true } }, sfx: {} });
    e.unlock();
    e.playMusic('town');
    expect(log).toEqual(['route /sound/town.mp3', 'play /sound/town.mp3 loop=true']);
    e.playMusic('town'); // already playing: left alone, no restart
    expect(log).toHaveLength(2);
  });

  it('stops a file track for mute and when another track is wanted', async () => {
    const { Ctx, element, log } = fakeAudio();
    const e = new AudioEngine(Ctx);
    e.setFiles({ url: (f) => `/sound/${f}`, element });
    e.load({ music: { a: { id: 'a', name: 'A', file: 'a.mp3', loop: true }, b: { id: 'b', name: 'B', file: 'b.mp3', loop: true } }, sfx: {} });
    e.unlock();
    e.playMusic('a');
    e.playMusic('b');
    expect(log.filter((l) => l.startsWith('play'))).toEqual(['play /sound/a.mp3 loop=true', 'play /sound/b.mp3 loop=true']);
    await new Promise((r) => setTimeout(r, 700));
    expect(log).toContain('pause /sound/a.mp3');
    e.setLevels('off', 'medium'); // the music setting's mute
    await new Promise((r) => setTimeout(r, 700));
    expect(log).toContain('pause /sound/b.mp3');
  });

  it('goes silent while the page is hidden and picks up where it left off when it comes back (note 58)', () => {
    const { Ctx, element, log, ctxCalls } = fakeAudio();
    const e = new AudioEngine(Ctx);
    e.setFiles({ url: (f) => `/sound/${f}`, element });
    e.load({ music: { town: { id: 'town', name: 'Town', file: 'town.mp3', loop: true } }, sfx: {} });
    e.unlock();
    e.playMusic('town');
    log.length = 0;
    ctxCalls.length = 0;
    e.setHidden(true);
    expect(ctxCalls).toEqual(['suspend']);
    expect(log).toEqual(['pause /sound/town.mp3']);
    e.unlock(); // a stray press while hidden does not bring the sound back
    expect(ctxCalls).toEqual(['suspend']);
    log.length = 0;
    e.setHidden(false);
    expect(ctxCalls).toEqual(['suspend', 'resume']);
    expect(log).toEqual(['play /sound/town.mp3 loop=true']);
  });

  it('stays silent when a file has no URL, and where there is no audio at all', () => {
    const { Ctx, log } = fakeAudio();
    const e = new AudioEngine(Ctx);
    e.load({ music: { gone: { id: 'gone', name: 'Gone', file: 'gone.mp3', loop: true } }, sfx: {} });
    e.unlock();
    expect(() => e.playMusic('gone')).not.toThrow();
    expect(log).toEqual([]);
    expect(() => new AudioEngine(null).playMusic('gone')).not.toThrow();
  });
});

describe('the audio engine unlocking on a phone', () => {
  it('keeps listening until the sound runs: a phone refuses the touch start and allows the touch end', async () => {
    // A stand-in AudioContext that starts only once the page allows it, as a phone does after a touch ends.
    let allowed = false;
    const node = () => ({ connect() {}, gain: { value: 0, setTargetAtTime() {} }, threshold: { value: 0 }, ratio: { value: 0 } });
    class Ctx {
      state = 'suspended';
      currentTime = 0;
      destination = {};
      createDynamicsCompressor = node;
      createGain = node;
      resume() {
        if (allowed) this.state = 'running';
        return Promise.resolve();
      }
    }
    const listeners = new Map<string, () => void>();
    const target = {
      addEventListener: (type: string, fn: () => void) => void listeners.set(type, fn),
      removeEventListener: (type: string) => void listeners.delete(type),
    };
    const e = new AudioEngine(Ctx as unknown as new () => AudioContext);
    e.installAutoUnlock(target as unknown as Pick<Window, 'addEventListener' | 'removeEventListener'>);
    listeners.get('pointerdown')!(); // the touch starts: refused
    await Promise.resolve();
    await Promise.resolve();
    expect(listeners.size).toBe(5); // still listening
    allowed = true;
    listeners.get('touchend')!(); // the touch ends: allowed
    await Promise.resolve();
    await Promise.resolve();
    expect(listeners.size).toBe(0);
  });
});
