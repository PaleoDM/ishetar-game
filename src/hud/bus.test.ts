import { beforeEach, describe, expect, it, vi } from 'vitest';
import { PARTY_SLOTS, hudBus, seatCards, type HudPartyMember } from './bus';

const member = (id: string): HudPartyMember => ({
  id,
  name: id,
  portraitKey: `face-${id}`,
  level: 3,
  hp: 10,
  maxHp: 20,
  mana: 4,
  maxMana: 8,
  conditions: [{ id: 'slowed', iconKey: 'icon-slowed', turns: 2 }],
  knockedOut: false,
});

describe('hudBus', () => {
  beforeEach(() => hudBus.reset());

  it('starts with no title and no party', () => {
    expect(hudBus.get()).toEqual({ mode: 'overworld', title: '' });
  });
  it('merges partial updates and notifies subscribers', () => {
    const seen: string[] = [];
    const off = hudBus.subscribe((s) => seen.push(`${s.mode}:${s.title}`));
    hudBus.set({ title: 'Town' });
    hudBus.set({ mode: 'battle' });
    expect(seen).toEqual(['overworld:Town', 'battle:Town']);
    off();
    hudBus.set({ title: 'later' });
    expect(seen).toHaveLength(2);
  });
  it('carries the party and turn order untouched', () => {
    const party = [member('a'), member('b')];
    hudBus.set({ mode: 'battle', party, round: 2 });
    expect(hudBus.get().party).toBe(party);
    expect(hudBus.get().round).toBe(2);
  });
  it('reset drops everything back to the default, with an optional title', () => {
    hudBus.set({ mode: 'battle', party: [member('a')], round: 3 });
    hudBus.reset('Field');
    expect(hudBus.get()).toEqual({ mode: 'overworld', title: 'Field' });
  });
  it('reset also notifies', () => {
    const fn = vi.fn();
    const off = hudBus.subscribe(fn);
    hudBus.reset();
    expect(fn).toHaveBeenCalledTimes(1);
    off();
  });
  it('routes card taps to listeners until they unsubscribe', () => {
    const taps: string[] = [];
    const off = hudBus.onCardTap((id) => taps.push(id));
    hudBus.emitCardTap('wren');
    off();
    hudBus.emitCardTap('azrael');
    expect(taps).toEqual(['wren']);
  });
  it('shows the provider outside battle and the published party in battle', () => {
    const polled = [member('p')];
    hudBus.setPartyProvider(() => polled);
    expect(hudBus.currentParty()).toBe(polled);
    const live = [member('live')];
    hudBus.set({ mode: 'battle', party: live });
    expect(hudBus.currentParty()).toBe(live);
    hudBus.reset();
    expect(hudBus.currentParty()).toBe(polled);
    hudBus.setPartyProvider(null);
    expect(hudBus.currentParty()).toEqual([]);
  });
  it('falls back to the published party when no provider is registered', () => {
    hudBus.setPartyProvider(null);
    const party = [member('a')];
    hudBus.set({ party });
    expect(hudBus.currentParty()).toBe(party);
  });
  it('has room for a full party plus a guest', () => {
    expect(PARTY_SLOTS).toBeGreaterThanOrEqual(6);
  });
  it('seats a guest in the last card whatever the roster size, and counts only the roster', () => {
    const g = { ...member('sprigg'), guest: true };
    for (const n of [0, 1, 3, 5]) {
      const roster = Array.from({ length: n }, (_, i) => member(`h${i}`));
      const { seats, roster: count } = seatCards([...roster, g]);
      expect(seats).toHaveLength(PARTY_SLOTS);
      expect(seats[PARTY_SLOTS - 1]?.id).toBe('sprigg');
      expect(seats.slice(0, n).map((m) => m?.id)).toEqual(roster.map((m) => m.id));
      expect(seats.slice(n, PARTY_SLOTS - 1).every((m) => m === null)).toBe(true);
      expect(count).toBe(n);
    }
    expect(seatCards([member('a')]).seats[PARTY_SLOTS - 1]).toBeNull(); // no guest: the guest card stays open
  });
});
