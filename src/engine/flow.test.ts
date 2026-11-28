/**
 * The slice loop as data, end to end without Phaser: field trigger -> battle on the rules engine ->
 * results written back to the session -> the encounter's victory or defeat event.
 */
import { beforeEach, describe, expect, it } from 'vitest';
import { checkOutcome, concludeBattle, createBattle, createRng } from '../rules';
import { applyHeroProgress, battleParty, newGameSession, placedEntity, replaceSession, session } from './session';
import { loadSave, writeSave } from './save';
import { evalCondition } from './story/conditions';
import { StoryRunner, type StoryHost } from './story/runner';
import { useTestEngine } from './testing';
import type { Campaign } from '../campaign';

let c: Campaign;
let battles: string[];
let warps: string[];
const host = (): StoryHost => ({
  say: async () => undefined,
  ask: async () => 0,
  wait: async () => undefined,
  refresh: () => undefined,
  illustration: async () => undefined,
  field: {
    moveEntity: async () => undefined,
    faceEntity: () => undefined,
    warp: async (map, x, y, f) => {
      warps.push(`${map} ${x},${y} ${f}`);
      session.position = { map, x, y, facing: f ?? 'down' };
    },
    startBattle: (enc) => void battles.push(enc),
    save: async () => undefined,
    openService: async () => undefined,
  },
});

beforeEach(() => {
  ({ campaign: c } = useTestEngine());
  battles = [];
  warps = [];
});

const markerShown = (id: string) => {
  const e = c.maps.outskirts.entities.find((x) => x.id === id)!;
  return !e.when || evalCondition(e.when, session);
};

describe('the slice loop', () => {
  it('overworld -> ridge battle -> victory -> the pack is gone; a shrine rest brings it back', async () => {
    const r = new StoryRunner(host());
    await r.fire({ on: 'approach', map: 'outskirts', entity: 'ridge-gloomling' });
    expect(battles).toEqual(['ridge']);

    const s = createBattle('ridge', battleParty(), session.bag);
    expect(s.units.map((u) => u.defId).sort()).toEqual(['emberling', 'gloomling', 'wren']);
    for (const u of s.units) if (u.side === 'enemy') Object.assign(u, { hp: 0, knockedOut: true });
    expect(checkOutcome(s)).toBe('victory');
    const done = concludeBattle(s, createRng(7), session.dropPity);
    applyHeroProgress(done.heroes);
    Object.assign(session.bag, done.bag);
    session.dropPity = done.nextBattleBonus;

    await r.fire({ on: 'victory', encounter: 'ridge' });
    expect(session.flags.ridge_cleared).toBe(true);
    expect(markerShown('ridge-gloomling')).toBe(false);

    await new StoryRunner(host()).fire({ on: 'interact', map: 'outskirts', entity: 'shrine' });
    expect(markerShown('ridge-gloomling')).toBe(true);
  });

  it('a defeat keeps XP, rests the party and wakes it at the shrine', async () => {
    const s = createBattle('ridge', battleParty(), session.bag);
    const hero = s.units.find((u) => u.side === 'hero')!;
    hero.xp = 42;
    Object.assign(hero, { hp: 0, knockedOut: true });
    expect(checkOutcome(s)).toBe('defeat');
    applyHeroProgress(concludeBattle(s, createRng(1), 0).heroes);
    expect(session.party[0]).toMatchObject({ knockedOut: true, xp: 42 });

    await new StoryRunner(host()).fire({ on: 'defeat', encounter: 'ridge' });
    expect(session.party[0]).toMatchObject({ knockedOut: false, hp: session.party[0].maxHp, xp: 42 });
    expect(warps).toEqual(['outskirts 7,16 up']);
  });

  it('an NPC moved by a story event is still moved after a save and a load (Q-4)', async () => {
    const moving: StoryHost = { ...host(), field: { ...host().field!, moveEntity: async (_id, path) => ({ ...path.at(-1)!, facing: 'right' as const }) } };
    session.flags.test_sage_wanders = true;
    await new StoryRunner(moving).fire({ on: 'enterMap', map: 'outskirts' });
    expect(placedEntity(session, 'outskirts', 'sage')).toEqual({ x: 9, y: 9, facing: 'right' });

    const store = new Map<string, string>();
    writeSave({ getItem: (k) => store.get(k) ?? null, setItem: (k, v) => void store.set(k, v) }, session, c, 1);
    replaceSession(newGameSession(c)); // a new game: the sage is back where the map puts it
    expect(placedEntity(session, 'outskirts', 'sage')).toBeNull();
    const r = loadSave({ getItem: (k) => store.get(k) ?? null, setItem: () => undefined }, c, 1);
    expect(r.ok).toBe(true);
    if (r.ok) replaceSession(r.session);
    expect(placedEntity(session, 'outskirts', 'sage')).toEqual({ x: 9, y: 9, facing: 'right' });
  });
});
