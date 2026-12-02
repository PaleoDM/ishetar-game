import { beforeEach, describe, expect, it } from 'vitest';
import { SAVE_FORMAT, loadSave, slotInfo, slotKey, writeSave, type SaveStorage } from './save';
import { session } from './session';
import { useTestEngine } from './testing';
import type { Campaign } from '../campaign';

const memory = (): SaveStorage & { map: Map<string, string> } => {
  const map = new Map<string, string>();
  return { map, getItem: (k) => map.get(k) ?? null, setItem: (k, v) => void map.set(k, v) };
};

let c: Campaign;
beforeEach(() => ({ campaign: c } = useTestEngine()));

describe('save slots', () => {
  it('round-trips a session, per campaign and slot', () => {
    const st = memory();
    session.flags.met_sage = true;
    session.bag.potion = 5;
    session.party[0].hp = 9;
    session.position = { map: 'outskirts', x: 8, y: 10, facing: 'left' };
    writeSave(st, session, c, 2, new Date('2026-11-27T12:00:00Z'));
    expect([...st.map.keys()]).toEqual(['ishetar:slice:slot2']);
    const r = loadSave(st, c, 2);
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.repairs).toEqual([]);
    expect(r.session.flags.met_sage).toBe(true);
    expect(r.session.bag.potion).toBe(5);
    expect(r.session.party[0].hp).toBe(9);
    expect(r.session.position).toEqual({ map: 'outskirts', x: 8, y: 10, facing: 'left' });
    expect(slotInfo(st, 'slice', 2)).toMatchObject({ summary: { level: 3, map: 'outskirts', mapName: 'Ishetar Outskirts' } });
  });

  it('tells empty, corrupt, newer and other-campaign slots apart', () => {
    const st = memory();
    expect(loadSave(st, c, 1)).toMatchObject({ ok: false, reason: 'empty' });
    st.setItem(slotKey('slice', 1), '{nope');
    expect(loadSave(st, c, 1)).toMatchObject({ ok: false, reason: 'corrupt' });
    st.setItem(slotKey('slice', 1), JSON.stringify({ format: SAVE_FORMAT + 1, campaign: 'slice', session: {} }));
    expect(loadSave(st, c, 1)).toMatchObject({ ok: false, reason: 'newer' });
    st.setItem(slotKey('slice', 1), JSON.stringify({ format: SAVE_FORMAT, campaign: 'rifthaven', session: {} }));
    expect(loadSave(st, c, 1)).toMatchObject({ ok: false, reason: 'other-campaign' });
    expect(slotInfo(st, 'slice', 3)).toBeNull();
  });

  it('repairs a save against changed content instead of crashing', () => {
    const st = memory();
    writeSave(st, session, c, 1);
    const file = JSON.parse(st.getItem(slotKey('slice', 1))!);
    file.session.bag = { potion: 1, 'old-elixir': 2 };
    file.session.party[0].hp = 999;
    file.session.party[0].equipped = ['blade', 'forgotten-spell'];
    file.session.party.push({ ...file.session.party[0], id: 'cut-hero' });
    file.session.position = { map: 'outskirts', x: 0, y: 0, facing: 'down' }; // a tree tile
    st.setItem(slotKey('slice', 1), JSON.stringify(file));
    const r = loadSave(st, c, 1);
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.session.bag).toEqual({ potion: 1 });
    expect(r.session.party.map((h) => h.id)).toEqual(['wren']);
    expect(r.session.party[0].hp).toBe(r.session.party[0].maxHp);
    expect(r.session.party[0].equipped).toEqual(['blade']);
    expect(r.session.position).toEqual({ map: 'outskirts', x: 6, y: 9, facing: 'down' });
    expect(r.repairs.length).toBeGreaterThanOrEqual(4);
  });
});

describe('remembered entity moves (Q-4)', () => {
  const round = (mutate: (file: { session: { entities: Record<string, unknown> } }) => void = () => {}) => {
    const st = memory();
    writeSave(st, session, c, 1);
    const key = slotKey('slice', 1);
    const file = JSON.parse(st.map.get(key)!);
    mutate(file);
    st.map.set(key, JSON.stringify(file));
    return loadSave(st, c, 1);
  };

  it('round-trips where a story event left an NPC', () => {
    session.entities['outskirts/sage'] = { x: 9, y: 9, facing: 'right' };
    const r = round();
    expect(r.ok && r.session.entities).toEqual({ 'outskirts/sage': { x: 9, y: 9, facing: 'right' } });
    expect(r.ok && r.repairs).toEqual([]);
  });

  it('drops a move whose map, entity or tile no longer exists, and says so', () => {
    session.entities['outskirts/sage'] = { x: 9, y: 9, facing: 'right' };
    const r = round((f) => {
      f.session.entities['gone-map/sage'] = { x: 1, y: 1, facing: 'down' };
      f.session.entities['outskirts/gone-npc'] = { x: 1, y: 1, facing: 'down' };
      f.session.entities['outskirts/sign'] = { x: 999, y: 1, facing: 'down' }; // off the map
      f.session.entities['outskirts/shrine'] = { x: 3, y: 3, facing: 'sideways' }; // not a facing
    });
    expect(r.ok && Object.keys(r.session.entities)).toEqual(['outskirts/sage']);
    expect(r.ok && r.repairs).toHaveLength(4);
  });

  it('survives a save with the field missing or malformed', () => {
    const r = round((f) => ((f.session as { entities?: unknown }).entities = 'nonsense'));
    expect(r.ok && r.session.entities).toEqual({});
  });

  it('the party may stand where an entity used to be, but not where it stands now', () => {
    const sage = c.maps.outskirts.entities.find((e) => e.id === 'sage')!;
    session.position = { map: 'outskirts', x: sage.at.x, y: sage.at.y, facing: 'down' };
    session.entities['outskirts/sage'] = { x: sage.at.x + 2, y: sage.at.y, facing: 'down' };
    const free = round();
    expect(free.ok && free.repairs).toEqual([]); // the sage has walked off its old tile
    session.position = { map: 'outskirts', x: sage.at.x + 2, y: sage.at.y, facing: 'down' };
    const blocked = round();
    expect(blocked.ok && blocked.repairs.join()).toContain('no longer walkable');
  });
});

describe('saved loadouts: gear, runes and chosen ability slots (no format change, Q-6)', () => {
  it('a chosen slot list, the equipped gear and rune and the pools round-trip as they were', () => {
    const st = memory();
    session.party[0].equipped = ['blade', 'flame-cross', 'guard', 'frost-lance'];
    session.party[0].gear = 'stillfoot-charm';
    session.party[0].rune = 'rune-of-might';
    session.gear = ['stillfoot-charm'];
    session.runes = ['rune-of-warding'];
    writeSave(st, session, c, 1);
    const r = loadSave(st, c, 1);
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.repairs).toEqual([]);
    expect(r.session.party[0]).toMatchObject({ equipped: ['blade', 'flame-cross', 'guard', 'frost-lance'], gear: 'stillfoot-charm', rune: 'rune-of-might' });
    expect(r.session.gear).toEqual(['stillfoot-charm']);
    expect(r.session.runes).toEqual(['rune-of-warding']);
  });

  it('puts the free attack back in slot 1 when a chosen list lost it', () => {
    const st = memory();
    writeSave(st, session, c, 1);
    const file = JSON.parse(st.getItem(slotKey('slice', 1))!);
    file.session.party[0].equipped = ['frost-lance', 'guard', 'forgotten-spell'];
    st.setItem(slotKey('slice', 1), JSON.stringify(file));
    const r = loadSave(st, c, 1);
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.session.party[0].equipped).toEqual(['blade', 'frost-lance', 'guard']);
    expect(r.repairs.some((m) => m.includes('free attack'))).toBe(true);
  });

  it('leaves a hero on the default loadout alone (an empty list is "the first learned")', () => {
    const st = memory();
    writeSave(st, session, c, 1);
    const r = loadSave(st, c, 1);
    expect(r.ok && r.session.party[0].equipped).toEqual([]);
  });
});

