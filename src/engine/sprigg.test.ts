/**
 * Sprigg, the guest (D-315, D-318, D-350, D-351, D-356 to D-360): level 4 for good, no XP, a seat the story fills and empties,
 * his gear coming home when he goes, and a save that carries him.
 */
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { getHero } from '../campaign';
import { ArtCatalogSchema } from '../campaign/schema';
import { testCampaignFiles } from '../campaign/testing';
import { concludeBattle, createBattleFromUnits, createHeroUnit, createMonsterUnit, createRng, newHeroProgress, resolveAction } from '../rules';
import { setArtCatalog } from './art';
import * as loadout from './loadout';
import { SAVE_FORMAT, buildSaveFile, loadSave, slotKey, writeSave, type SaveStorage } from './save';
import { applyHeroProgress, battleParty, guestFlag, newGameSession, partyMembers, replaceSession, restParty, session } from './session';
import { StoryRunner, type StoryHost } from './story/runner';
import { useTestEngine } from './testing';

const host = (): StoryHost => ({
  say: async () => undefined,
  ask: async () => 0,
  wait: async () => undefined,
  refresh: () => undefined,
  illustration: async () => undefined,
  field: { moveEntity: async () => undefined, faceEntity: () => undefined, warp: async () => undefined, startBattle: () => undefined, save: async () => undefined, openService: async () => undefined },
});
const run = (...a: Parameters<StoryRunner['runActions']>[0]) => new StoryRunner(host()).runActions(a, 0);
const join = () => run({ do: 'guestJoin', hero: 'sprigg' });

beforeAll(() => void useTestEngine('ishetar'));
beforeEach(() => {
  const { campaign } = useTestEngine('ishetar');
  setArtCatalog(ArtCatalogSchema.parse(testCampaignFiles(campaign.manifest.artPack)['art/catalog.json']));
  for (const h of session.party) h.level = 5; // a party at the Chapter 2 cap: the guest still comes in at 4
});

describe('who Sprigg is', () => {
  it('has the locked numbers, a four-row table, and the learnset', () => {
    const d = getHero('sprigg');
    expect(d.guest).toBe(true);
    expect(d.growth).toHaveLength(4);
    expect(d.growth.at(-1)).toEqual({ maxHp: 25, maxMana: 16, attack: 6, defense: 15, magic: 14, resilience: 5, speed: 1 });
    expect(d.learnset.map((l) => [l.abilityId, l.level])).toEqual([['spore-shot', 1], ['stun-spore', 1], ['regrowth', 3]]);
  });

  it('joins at level 4 whatever the party is, with all three abilities and full HP and mana', async () => {
    await join();
    expect(session.guest).toMatchObject({ id: 'sprigg', level: 4, xp: 0, hp: 25, maxHp: 25, mana: 16, maxMana: 16 });
    const u = createHeroUnit(session.guest!, { x: 1, y: 1 });
    expect([u.attack, u.defense, u.magic, u.resilience, u.speed]).toEqual([6, 15, 14, 5, 1]);
    expect(u.abilities).toEqual(expect.arrayContaining(['spore-shot', 'stun-spore', 'regrowth']));
  });

  it('sits in the sixth seat: in the party list and the fighting party, last', async () => {
    await join();
    expect(partyMembers().at(-1)?.id).toBe('sprigg');
    expect(battleParty().at(-1)?.id).toBe('sprigg');
    expect(session.flags[guestFlag('sprigg', 'joined')]).toBe(true);
    expect(session.flags[guestFlag('sprigg', 'left')]).toBe(false);
  });
});

describe('leaving', () => {
  it('sends his gear and rune back to the party pack, empties the seat and sets the left flag', async () => {
    await join();
    session.gear.push('wardstone');
    session.runes.push('damage-rune');
    expect(loadout.equip(session, 'sprigg', 'gear', 'wardstone').ok).toBe(true);
    expect(loadout.equip(session, 'sprigg', 'rune', 'damage-rune').ok).toBe(true);
    expect(session.gear).not.toContain('wardstone');
    await run({ do: 'guestLeave' });
    expect(session.guest).toBeNull();
    expect(session.gear).toContain('wardstone');
    expect(session.runes).toContain('damage-rune');
    expect(session.flags[guestFlag('sprigg', 'left')]).toBe(true);
    expect(session.flags[guestFlag('sprigg', 'joined')]).toBe(true);
  });

  it('leaving with an empty seat does nothing, and joining again clears the left flag', async () => {
    await run({ do: 'guestLeave' });
    expect(session.guest).toBeNull();
    await join();
    await run({ do: 'guestLeave' });
    await join();
    expect(session.flags[guestFlag('sprigg', 'left')]).toBe(false);
    expect(session.guest?.id).toBe('sprigg');
  });
});

describe('gear', () => {
  it('he is fitted through the same loadout as the others, and can take a piece from a hero', async () => {
    await join();
    const holder = session.party[0];
    holder.gear = 'wardstone';
    expect(loadout.equip(session, 'sprigg', 'gear', 'wardstone')).toMatchObject({ ok: true, tookFrom: holder.id });
    expect(session.guest?.gear).toBe('wardstone');
    expect(loadout.gearHolder(session, 'wardstone')?.id).toBe('sprigg');
  });
});

describe('no XP, no levels', () => {
  const fight = () => {
    const g = createHeroUnit(session.guest!, { x: 1, y: 1 });
    const foe = createMonsterUnit('ch2-imp', { x: 2, y: 1 }, { id: 'imp', name: 'Imp' });
    foe.hp = 1;
    return { s: createBattleFromUnits({ width: 8, height: 8, units: [g, foe] }), g };
  };

  it('his actions and a kill earn nothing, and he is still level 4 after the battle', async () => {
    await join();
    const { s, g } = fight();
    const r = resolveAction(s, g.id, { type: 'ability', abilityId: 'spore-shot', target: { x: 2, y: 1 } }, createRng(3));
    expect(r.xp.filter((x) => x.unitId === 'sprigg')).toEqual([]);
    s.units.find((u) => u.id === 'imp')!.hp = 0;
    s.outcome = 'victory';
    const done = concludeBattle(s, createRng(1));
    applyHeroProgress(done.heroes);
    expect(session.guest).toMatchObject({ id: 'sprigg', level: 4, xp: 0 });
    expect(done.levelUps).toEqual([]);
  });

  it('he is not counted in the party-together measure: a hero a long way ahead of him is not cut for it', async () => {
    await join();
    const wren = createHeroUnit(newHeroProgress(session.party[0].id, 3), { x: 1, y: 1 });
    const g = createHeroUnit({ ...session.guest!, level: 1 }, { x: 1, y: 3 }); // far behind, as no real Sprigg is
    const foe = createMonsterUnit('ch2-imp', { x: 2, y: 1 }, { id: 'imp', name: 'Imp' });
    foe.hp = 999;
    foe.maxHp = 999;
    const s = createBattleFromUnits({ width: 8, height: 8, units: [wren, g, foe] });
    const r = resolveAction(s, wren.id, { type: 'ability', abilityId: wren.abilities[0], target: { x: 2, y: 1 } }, createRng(2));
    const got = r.xp.filter((x) => x.unitId === wren.id).reduce((n, x) => n + x.amount, 0);
    expect(got).toBeGreaterThan(0);
    const alone = createBattleFromUnits({ width: 8, height: 8, units: [createHeroUnit(newHeroProgress(session.party[0].id, 3), { x: 1, y: 1 }), { ...foe, hp: 999 }] });
    const r2 = resolveAction(alone, wren.id, { type: 'ability', abilityId: wren.abilities[0], target: { x: 2, y: 1 } }, createRng(2));
    expect(got).toBe(r2.xp.filter((x) => x.unitId === wren.id).reduce((n, x) => n + x.amount, 0));
  });

  it('he still counts as an ally: a heal on him works, and his level stays 4', async () => {
    await join();
    const lyra = createHeroUnit(newHeroProgress('lyra', 3), { x: 1, y: 1 });
    const g = createHeroUnit(session.guest!, { x: 2, y: 1 });
    g.hp = 5;
    const s = createBattleFromUnits({ width: 8, height: 8, units: [lyra, g] });
    const r = resolveAction(s, lyra.id, { type: 'ability', abilityId: 'cure-light-wounds', target: { x: 2, y: 1 } }, createRng(1));
    expect(g.hp).toBeGreaterThan(5);
    expect(r.xp.some((x) => x.unitId === lyra.id)).toBe(true); // the healer is paid for helping him
    expect(g.level).toBe(4);
  });
});

describe('a knocked-out guest', () => {
  it('is kept in the seat after the battle, and wakes with the party at a shrine', async () => {
    await join();
    const g = { ...session.guest!, hp: 0, knockedOut: true };
    applyHeroProgress([g]);
    expect(session.guest).toMatchObject({ id: 'sprigg', knockedOut: true });
    restParty();
    expect(session.guest).toMatchObject({ id: 'sprigg', knockedOut: false, hp: 25 });
  });
});

describe('the save', () => {
  const memory = (): SaveStorage => {
    const map = new Map<string, string>();
    return { getItem: (k) => map.get(k) ?? null, setItem: (k, v) => void map.set(k, v) };
  };

  it('carries Sprigg with his gear and loads with no repairs', async () => {
    const { campaign } = useTestEngine('ishetar');
    await join();
    session.gear.push('wardstone');
    loadout.equip(session, 'sprigg', 'gear', 'wardstone');
    const store = memory();
    writeSave(store, session, campaign, 1);
    const back = loadSave(store, campaign, 1);
    expect(back.ok).toBe(true);
    if (!back.ok) return;
    expect(back.repairs).toEqual([]);
    expect(back.session.guest).toEqual(session.guest);
    expect(back.session.flags[guestFlag('sprigg', 'joined')]).toBe(true);
    expect(buildSaveFile(back.session, campaign, 'x').format).toBe(SAVE_FORMAT);
    expect(slotKey(campaign.id, 1)).toBeTruthy();
  });

  it('a save made before he joins still loads: no guest, and no flags', () => {
    const { campaign } = useTestEngine('ishetar');
    replaceSession(newGameSession(campaign));
    const store = memory();
    writeSave(store, session, campaign, 1);
    const back = loadSave(store, campaign, 1);
    expect(back.ok && back.session.guest).toBeNull();
  });
});
