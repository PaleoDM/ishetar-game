import { beforeEach, describe, expect, it } from 'vitest';
import { SAVE_FORMAT, buildSaveFile, type SaveFile } from './save';
import { CODE_PREFIX, cleanPasted, crc32, decodeSaveCode, encodeSaveCode, importRefusal, importSaveText, saveFileName } from './saveCode';
import { session } from './session';
import { useTestEngine } from './testing';
import type { Campaign } from '../campaign';

let c: Campaign;
let file: SaveFile;
beforeEach(() => {
  ({ campaign: c } = useTestEngine());
  session.flags.met_sage = true;
  session.bag.potion = 4;
  session.playMs = 3_725_000;
  session.party[0].hp = 7;
  file = buildSaveFile(session, c, '2026-11-27T12:00:00.000Z');
});

describe('save code', () => {
  it('round-trips a save through a code and through a file', async () => {
    const code = await encodeSaveCode(file);
    expect(code.startsWith(`${CODE_PREFIX}.`)).toBe(true);
    const r = await importSaveText(code, c);
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.repairs).toEqual([]);
    expect(r.file.session.flags.met_sage).toBe(true);
    expect(r.file.session.bag.potion).toBe(4);
    expect(r.file.session.party[0].hp).toBe(7);
    expect(r.file.summary.playMs).toBe(3_725_000);
    expect(r.file.savedAt).toBe('2026-11-27T12:00:00.000Z');
    const viaFile = await importSaveText(JSON.stringify(file, null, 2), c);
    expect(viaFile).toMatchObject({ ok: true });
  });

  it('is compact: deflated, the code is shorter than the JSON even after base64 (and far shorter for a real, longer save)', async () => {
    const code = await encodeSaveCode(file);
    expect(code.length).toBeLessThan(JSON.stringify(file).length);
    const big = { ...file, session: { ...file.session, flags: Object.fromEntries(Array.from({ length: 300 }, (_, i) => [`event:story-beat-${i}`, true])) } };
    expect((await encodeSaveCode(big)).length).toBeLessThan(JSON.stringify(big).length * 0.3);
    expect(code).toMatch(/^ISH1\.z\.[A-Za-z0-9_-]+\.[0-9a-f]{8}$/);
  });

  it('forgives whitespace, line breaks and wrapping quotes from a paste', async () => {
    const code = await encodeSaveCode(file);
    const messy = `  "${code.slice(0, 30)}\n${code.slice(30, 90)} \r\n${code.slice(90)}"  `;
    expect(cleanPasted(messy)).toBe(code);
    expect((await importSaveText(messy, c)).ok).toBe(true);
  });

  it('computes a standard CRC-32', () => {
    expect(crc32('123456789')).toBe('cbf43926');
    expect(crc32('')).toBe('00000000');
  });

  it('refuses a changed character with a checksum failure, before decoding', async () => {
    const code = await encodeSaveCode(file);
    const parts = code.split('.');
    parts[2] = parts[2].slice(0, 10) + (parts[2][10] === 'A' ? 'B' : 'A') + parts[2].slice(11);
    const r = await importSaveText(parts.join('.'), c);
    expect(r).toMatchObject({ ok: false, reason: 'checksum' });
    expect(importRefusal(r as never)).toMatch(/doesn't add up/);
  });

  it('refuses garbage, empty text, truncated codes and broken JSON as corrupt or empty', async () => {
    expect(await importSaveText('', c)).toMatchObject({ ok: false, reason: 'empty' });
    expect(await importSaveText('   \n ', c)).toMatchObject({ ok: false, reason: 'empty' });
    expect(await importSaveText('hello world', c)).toMatchObject({ ok: false, reason: 'corrupt' });
    expect(await importSaveText('{"format": 2,', c)).toMatchObject({ ok: false, reason: 'corrupt' });
    const code = await encodeSaveCode(file);
    expect(await importSaveText(code.slice(0, code.length - 12), c)).toMatchObject({ ok: false });
    // A valid checksum over a payload that is not a deflate stream.
    const junk = 'AAAA';
    expect(await decodeSaveCode(`${CODE_PREFIX}.z.${junk}.${crc32(junk)}`)).toMatchObject({ ok: false, reason: 'corrupt' });
    expect(await decodeSaveCode(`${CODE_PREFIX}.q.${junk}.${crc32(junk)}`)).toMatchObject({ ok: false, reason: 'corrupt' });
  });

  it('refuses JSON that is not a save', async () => {
    expect(await importSaveText('[]', c)).toMatchObject({ ok: false, reason: 'corrupt' });
    expect(await importSaveText('{"hello":1}', c)).toMatchObject({ ok: false, reason: 'corrupt' });
    expect(await importSaveText(JSON.stringify({ ...file, session: null }), c)).toMatchObject({ ok: false, reason: 'corrupt' });
    expect(await importSaveText(JSON.stringify({ ...file, savedAt: 'yesterday' }), c)).toMatchObject({ ok: false, reason: 'corrupt' });
  });

  it('refuses a newer format and another campaign, and says so', async () => {
    const newer = await importSaveText(JSON.stringify({ ...file, format: SAVE_FORMAT + 1 }), c);
    expect(newer).toMatchObject({ ok: false, reason: 'newer' });
    expect(importRefusal(newer as never)).toMatch(/newer version/);
    const other = await importSaveText(await encodeSaveCode({ ...file, campaign: 'rifthaven' }), c);
    expect(other).toMatchObject({ ok: false, reason: 'other-campaign', detail: 'rifthaven' });
    expect(importRefusal(other as never, 'Slice')).toMatch(/another campaign \(rifthaven\), not Slice/);
  });

  it('migrates an older save on import and drops its legacy settings', async () => {
    const legacy = { ...file, format: 1, session: { ...file.session, settings: { skipCutaways: true, autoMessages: true } } };
    const r = await importSaveText(JSON.stringify(legacy), c);
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.file.format).toBe(SAVE_FORMAT);
    expect('settings' in r.file.session).toBe(false);
  });

  it('runs imported saves through the sanitizer and derives the summary itself', async () => {
    const dirty: SaveFile = JSON.parse(JSON.stringify(file));
    dirty.session.bag = { potion: 1, 'old-elixir': 2 };
    dirty.session.party[0].hp = 999;
    dirty.session.position = { map: 'no-such-map', x: 1, y: 1, facing: 'down' };
    dirty.summary = { level: 99, map: 'x', mapName: 'Lies', playMs: 1 };
    const r = await importSaveText(JSON.stringify(dirty), c);
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.file.session.bag).toEqual({ potion: 1 });
    expect(r.file.session.party[0].hp).toBe(r.file.session.party[0].maxHp);
    expect(r.file.session.position.map).toBe('outskirts');
    expect(r.file.summary).toMatchObject({ level: 3, mapName: 'Ishetar Outskirts', playMs: 3_725_000 });
    expect(r.repairs.length).toBeGreaterThanOrEqual(2);
  });

  it('names exported files by campaign and slot', () => {
    expect(saveFileName('slice', 2)).toBe('ishetar-slice-slot2.json');
  });
});
