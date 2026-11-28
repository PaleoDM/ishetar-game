import { beforeEach, describe, expect, it } from 'vitest';
import { SAVE_FORMAT, SAVE_SLOTS, acceptSaveFile, deleteSave, loadSave, readSlotFile, slotKey, storeSaveFile, writeSave, type SaveStorage } from './save';
import { brokenLabel, formatPlayTime, formatSavedAt, latestSlot, listSlots } from './slots';
import { session } from './session';
import { useTestEngine } from './testing';
import type { Campaign } from '../campaign';

const memory = (withRemove = true): SaveStorage & { map: Map<string, string> } => {
  const map = new Map<string, string>();
  const st: SaveStorage & { map: Map<string, string> } = { map, getItem: (k) => map.get(k) ?? null, setItem: (k, v) => void map.set(k, v) };
  if (withRemove) st.removeItem = (k) => void map.delete(k);
  return st;
};

let c: Campaign;
beforeEach(() => ({ campaign: c } = useTestEngine()));

describe('slot listing', () => {
  it('lists empty, filled and broken slots and picks the newest as Continue', () => {
    const st = memory();
    expect(listSlots(st, 'slice').map((v) => v.kind)).toEqual(['empty', 'empty', 'empty']);
    expect(latestSlot(listSlots(st, 'slice'))).toBeNull();
    writeSave(st, session, c, 1, new Date('2026-11-01T10:00:00Z'));
    writeSave(st, session, c, 3, new Date('2026-11-20T10:00:00Z'));
    st.setItem(slotKey('slice', 2), '{broken');
    const views = listSlots(st, 'slice');
    expect(views.map((v) => v.kind)).toEqual(['filled', 'broken', 'filled']);
    expect(views).toHaveLength(SAVE_SLOTS);
    expect(latestSlot(views)).toBe(3);
  });

  it('never picks a broken slot, and ties go to the lower slot', () => {
    const st = memory();
    st.setItem(slotKey('slice', 1), JSON.stringify({ format: SAVE_FORMAT + 1, campaign: 'slice', session: {} }));
    expect(latestSlot(listSlots(st, 'slice'))).toBeNull();
    const t = new Date('2026-11-20T10:00:00Z');
    writeSave(st, session, c, 2, t);
    writeSave(st, session, c, 3, t);
    expect(latestSlot(listSlots(st, 'slice'))).toBe(2);
  });

  it('keeps each campaign separate', () => {
    const st = memory();
    writeSave(st, session, c, 1);
    expect(listSlots(st, 'ishetar')[0].kind).toBe('empty');
  });

  it('labels broken slots', () => {
    expect(brokenLabel('newer')).toMatch(/newer/);
    expect(brokenLabel('other-campaign')).toMatch(/another campaign/);
    expect(brokenLabel('corrupt')).toMatch(/Damaged/);
  });
});

describe('deleting', () => {
  it('empties a slot with removeItem or, without it, with an empty string', () => {
    for (const withRemove of [true, false]) {
      const st = memory(withRemove);
      writeSave(st, session, c, 1);
      deleteSave(st, 'slice', 1);
      expect(listSlots(st, 'slice')[0].kind).toBe('empty');
      expect(loadSave(st, c, 1)).toMatchObject({ ok: false, reason: 'empty' });
    }
  });
});

describe('format migration', () => {
  it('reads a format-1 save: settings are dropped, everything else survives', () => {
    const st = memory();
    writeSave(st, session, c, 1);
    const file = JSON.parse(st.getItem(slotKey('slice', 1))!);
    file.format = 1;
    file.session.settings = { skipCutaways: true, autoMessages: true };
    file.session.flags.old = true;
    st.setItem(slotKey('slice', 1), JSON.stringify(file));
    const r = loadSave(st, c, 1);
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.file.format).toBe(SAVE_FORMAT);
    expect('settings' in r.session).toBe(false);
    expect(r.session.flags.old).toBe(true);
    expect(r.repairs).toEqual([]);
  });

  it('reads a format-2 save: no entity moves were recorded, so entities stand where their maps put them (Q-4)', () => {
    const st = memory();
    writeSave(st, session, c, 1);
    const file = JSON.parse(st.getItem(slotKey('slice', 1))!);
    file.format = 2;
    delete file.session.entities;
    file.session.flags.old = true;
    st.setItem(slotKey('slice', 1), JSON.stringify(file));
    const r = loadSave(st, c, 1);
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.file.format).toBe(SAVE_FORMAT);
    expect(r.session.entities).toEqual({});
    expect(r.session.flags.old).toBe(true);
    expect(r.repairs).toEqual([]);
  });

  it('migrates a format-1 save through both steps', () => {
    const st = memory();
    writeSave(st, session, c, 1);
    const file = JSON.parse(st.getItem(slotKey('slice', 1))!);
    file.format = 1;
    delete file.session.entities;
    file.session.settings = { skipCutaways: true };
    st.setItem(slotKey('slice', 1), JSON.stringify(file));
    const r = loadSave(st, c, 1);
    expect(r.ok && r.session.entities).toEqual({});
    expect(r.ok && 'settings' in r.session).toBe(false);
  });

  it('strips a stray settings field from a session even without a version bump', () => {
    const st = memory();
    writeSave(st, session, c, 1);
    const file = JSON.parse(st.getItem(slotKey('slice', 1))!);
    file.session.settings = { skipCutaways: true };
    st.setItem(slotKey('slice', 1), JSON.stringify(file));
    const r = loadSave(st, c, 1);
    expect(r.ok && 'settings' in r.session).toBe(false);
  });
});

describe('exporting and re-importing a slot', () => {
  it('moves a save between slots through the same checks', () => {
    const st = memory();
    session.playMs = 61_000;
    writeSave(st, session, c, 1, new Date('2026-11-02T08:30:00Z'));
    const out = readSlotFile(st, 'slice', 1);
    expect(out.ok).toBe(true);
    if (!out.ok) return;
    const acc = acceptSaveFile(JSON.parse(JSON.stringify(out.file)), c);
    expect(acc.ok).toBe(true);
    if (!acc.ok) return;
    storeSaveFile(st, c, 2, acc.file);
    expect(listSlots(st, 'slice').map((v) => v.kind)).toEqual(['filled', 'filled', 'empty']);
    expect(readSlotFile(st, 'slice', 2)).toMatchObject({ ok: true, file: { savedAt: '2026-11-02T08:30:00.000Z', summary: { playMs: 61_000 } } });
    expect(readSlotFile(st, 'slice', 3)).toMatchObject({ ok: false, reason: 'empty' });
  });
});

describe('printing', () => {
  it('formats play time', () => {
    expect(formatPlayTime(0)).toBe('0:00:00');
    expect(formatPlayTime(3_725_000)).toBe('1:02:05');
    expect(formatPlayTime(100 * 3600 * 1000)).toBe('100:00:00');
    expect(formatPlayTime(-5)).toBe('0:00:00');
    expect(formatPlayTime(NaN)).toBe('0:00:00');
  });

  it('formats the saved-at time, adding the year when it is not this year', () => {
    const d = new Date(2026, 10, 27, 14, 5);
    expect(formatSavedAt(d.toISOString(), new Date(2026, 11, 1))).toBe('11/27 14:05');
    expect(formatSavedAt(d.toISOString(), new Date(2027, 0, 5))).toBe('11/27/26');
    expect(formatSavedAt('nope')).toBe('--');
  });
});
