/**
 * CHAPTER 2'S MONSTERS (piece 6): the twelve stat blocks of D-364 to D-378, each checked against the log, plus the three devils fight 5
 * reuses (D-377) and what the new AI profile does with them. Every number below is typed from its D-entry, not read from the data.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { campaign, getAbility, getMonster, moveCost, tuning } from '../campaign';
import { useTestCampaign } from '../campaign/testing';
import { chooseAction, createBattleFromUnits, createHeroUnit, createMonsterUnit, newHeroProgress, scriptedRng, startNextTurn } from './index';
import type { BattleState, Unit } from './types';
import catalog from '../../content/ishetar/art/catalog.json';
import { MONSTER_BATTLE_IDS, MONSTER_MAP_IDS } from '../../content/ishetar/art/sprites';

beforeAll(() => void useTestCampaign('ishetar'));

interface Block {
  id: string;
  d: string;
  name: string;
  level: number;
  profile: string;
  tier: string;
  moveType: string;
  hp: number;
  mana: number;
  atk: number;
  def: number;
  mag: number;
  res: number;
  spd: number;
  abilities: string[];
  art?: string;
  boss?: boolean;
}

const BLOCKS: Block[] = [
  { id: 'skeleton-soldier', d: 'D-364', name: 'Skeleton Soldier', level: 4, profile: 'brute', tier: 'instinct', moveType: 'armored', hp: 16, mana: 0, atk: 5, def: 13, mag: 8, res: 1, spd: 0, abilities: ['sword-slash'] },
  { id: 'skeleton-archer', d: 'D-365', name: 'Skeleton Archer', level: 4, profile: 'hunter', tier: 'cunning', moveType: 'foot', hp: 12, mana: 0, atk: 5, def: 12, mag: 8, res: 1, spd: 0, abilities: ['bow-shot'] },
  { id: 'zombie', d: 'D-366', name: 'Zombie', level: 4, profile: 'brute', tier: 'instinct', moveType: 'armored', hp: 26, mana: 0, atk: 4, def: 10, mag: 6, res: 2, spd: 0, abilities: ['club-smash'] },
  { id: 'restless-spirit', d: 'D-367', name: 'Restless Spirit', level: 4, profile: 'caster', tier: 'cunning', moveType: 'flying', hp: 12, mana: 8, atk: 3, def: 11, mag: 13, res: 3, spd: 2, abilities: ['arcane-bolt', 'hold'] },
  { id: 'mocking-reflection', d: 'D-368', name: 'Mocking Reflection', level: 4, profile: 'caster', tier: 'cunning', moveType: 'flying', hp: 13, mana: 6, atk: 3, def: 12, mag: 13, res: 3, spd: 2, abilities: ['fear', 'arcane-bolt'] },
  { id: 'wraith', d: 'D-369', name: 'Wraith', level: 4, profile: 'brute', tier: 'cunning', moveType: 'skirmisher', hp: 28, mana: 0, atk: 5, def: 13, mag: 10, res: 3, spd: 1, abilities: ['scratch', 'expose-weakness'] },
  { id: 'ghoul', d: 'D-370', name: 'Ghoul', level: 4, profile: 'skirmisher', tier: 'cunning', moveType: 'skirmisher', hp: 14, mana: 3, atk: 6, def: 12, mag: 8, res: 1, spd: 4, abilities: ['scratch', 'paralyzing-tongue'] },
  { id: 'ghast', d: 'D-372', name: 'Ghast', level: 4, profile: 'brute', tier: 'cunning', moveType: 'foot', hp: 30, mana: 0, atk: 5, def: 12, mag: 9, res: 2, spd: 2, abilities: ['bite'] },
  { id: 'burning-lieutenant', d: 'D-373', name: 'Burning Lieutenant', level: 4, profile: 'boss', tier: 'tactical', moveType: 'armored', hp: 36, mana: 9, atk: 6, def: 14, mag: 13, res: 3, spd: 2, abilities: ['sword-slash', 'flame-sphere', 'rekindle'], art: 'lieutenant' },
  { id: 'shieldbearer', d: 'D-374', name: 'Shieldbearer', level: 4, profile: 'guard', tier: 'cunning', moveType: 'armored', hp: 24, mana: 6, atk: 4, def: 15, mag: 8, res: 2, spd: 0, abilities: ['slam', 'shield-ally'] },
  { id: 'torchbearer', d: 'D-375', name: 'Torchbearer', level: 4, profile: 'hunter', tier: 'cunning', moveType: 'foot', hp: 14, mana: 8, atk: 5, def: 11, mag: 12, res: 2, spd: 1, abilities: ['fire-spit', 'entangle'] },
  { id: 'erinyes', d: 'D-378', name: 'Erinyes', level: 5, profile: 'boss', tier: 'tactical', moveType: 'flying', hp: 60, mana: 12, atk: 7, def: 15, mag: 14, res: 4, spd: 4, abilities: ['sword-slash', 'bow-shot', 'hold'], boss: true },
];

/** A compiled dice spec: `count`d`sides` plus `fixed`. */
const d = (count: number, sides: number, fixed = 0) => ({ count, sides, fixed });

describe('the twelve stat blocks match the log', () => {
  for (const b of BLOCKS) {
    it(`${b.name} (${b.d})`, () => {
      const m = getMonster(b.id);
      expect(m.name).toBe(b.name);
      expect(m.level).toBe(b.level);
      expect(m.profile).toBe(b.profile);
      expect(m.tier).toBe(b.tier);
      expect(m.moveType).toBe(b.moveType);
      expect(m.stats).toEqual({ maxHp: b.hp, maxMana: b.mana, attack: b.atk, defense: b.def, magic: b.mag, resilience: b.res, speed: b.spd });
      expect(m.abilities).toEqual(b.abilities);
      expect(!!m.boss).toBe(!!b.boss);
      expect(m.art).toBe(b.art ?? b.id);
      expect(m.description.length).toBeGreaterThan(0);
      // fights 1 to 4 use the normal loot table (D-354); fight 5's reward is a rune given by its scene (D-354, D-355), not a table
      expect(m.drops).toBe(b.id === 'erinyes' ? null : 'chapter-1-drops');
    });
  }

  it('each ability is the one the log names, unchanged', () => {
    for (const [id, want] of Object.entries({
      'sword-slash': { range: 1, roll: 'attack', damage: d(2, 4) },
      'bow-shot': { range: 3, roll: 'attack', damage: d(1, 8) },
      'club-smash': { range: 1, roll: 'attack', damage: d(2, 4) },
      scratch: { range: 1, damage: d(1, 6) },
      bite: { range: 1, roll: 'attack', damage: d(1, 8) },
      slam: { range: 1, roll: 'attack', damage: d(1, 4) },
      'fire-spit': { range: 2, roll: 'attack', damage: d(1, 4), cost: 0 },
      entangle: { cost: 4, range: 2, shape: 'cross', roll: 'save', damage: d(1, 6) },
      'paralyzing-tongue': { cost: 3, range: 1, roll: 'attack', damage: d(1, 6), condition: { id: 'held', turns: 1 } },
      'flame-sphere': { cost: 6, range: 2, shape: 'cross', roll: 'save', damage: d(4, 4) },
      rekindle: { cost: 3, range: 0, target: 'self', condition: { id: 'mending', turnsDice: d(1, 4, 1), magnitudeDice: d(1, 6, 3) } },
      'shield-ally': { cost: 3, range: 2, target: 'ally', condition: { id: 'shielded', turnsDice: d(1, 4, 2) } },
      hold: { cost: 4, range: 2, roll: 'save' },
    })) expect(getAbility(id), id).toMatchObject(want);
  });

  it('the Erinyes has the boss flag and Vessan\'s extra turn; the Lieutenant has the boss profile but not the flag', () => {
    expect(getMonster('erinyes').traits).toEqual([{ kind: 'extra-turn', slots: 1 }]);
    expect(getMonster('burning-lieutenant').boss).toBeFalsy();
    expect(getMonster('burning-lieutenant').profile).toBe('boss');
  });

  it('the Wraith cannot cross water, the Reflections and Spirits glide over it', () => {
    expect(moveCost('skirmisher', 'water')).toBe(Infinity);
    expect(moveCost('flying', 'water')).toBe(1);
    expect(moveCost('skirmisher', 'rough')).toBe(1);
    expect(moveCost('armored', 'rough')).toBe(3);
  });
});

describe('fight 5\'s devils (D-377) keep Chapter 1\'s, so Chapter 1\'s fights keep Chapter 1\'s numbers', () => {
  const PAIRS: [string, string][] = [['ch2-spined-devil', 'spined-devil'], ['ch2-hellhound', 'hellhound'], ['ch2-imp', 'imp']];
  for (const [mine, theirs] of PAIRS) {
    it(`${mine} is ${theirs}'s name, art and abilities`, () => {
      const a = getMonster(mine);
      const b = getMonster(theirs);
      expect([a.name, a.art, a.abilities, a.profile, a.moveType]).toEqual([b.name, b.art, b.abilities, b.profile, b.moveType]);
      expect(a.level).toBeGreaterThan(b.level - 1);
      expect(a.stats.maxHp).toBeGreaterThan(b.stats.maxHp);
    });
  }
  it('Chapter 1\'s devils are untouched', () => {
    expect(getMonster('spined-devil').stats).toMatchObject({ maxHp: 22, attack: 5, defense: 14, magic: 12, resilience: 3, speed: 1 });
    expect(getMonster('hellhound').stats).toMatchObject({ maxHp: 20, maxMana: 6, attack: 6, defense: 13, speed: 3 });
    expect(getMonster('imp').stats).toMatchObject({ maxHp: 8, attack: 4, defense: 12, speed: 2 });
  });
});

describe('every one has its art', () => {
  const ids = [...BLOCKS.map((b) => b.art ?? b.id), 'spined-devil', 'hellhound', 'imp'];
  it('a map sprite and an attack-scene sprite from the art agent, and a catalog entry with only the face still a stand-in', () => {
    for (const id of ids) {
      expect(MONSTER_MAP_IDS, id).toContain(id);
      expect(MONSTER_BATTLE_IDS, id).toContain(id);
    }
    for (const b of BLOCKS) {
      const c = (catalog.characters as Record<string, { placeholder?: string[] | true }>)[b.art ?? b.id];
      expect(c.placeholder, b.id).toEqual(['face']);
    }
  });
  it('every monster in the data names a catalogued character', () => {
    for (const m of Object.values(campaign().monsters)) expect(Object.keys(catalog.characters), m.id).toContain(m.art);
  });
});

describe('the Shieldbearer\'s guard profile (D-374)', () => {
  const choose = (s: BattleState, id: string) => {
    startNextTurn(s, scriptedRng([20, 1, 1, 1]));
    return chooseAction(s, id, scriptedRng([10, 10, 10, 10]));
  };
  const mon = (id: string, x: number, y: number): Unit => createMonsterUnit(id, { x, y }, { id: `${id}-${x}-${y}`, name: id });
  const vicas = (x: number, y: number): Unit => createHeroUnit(newHeroProgress('vicas', 4), { x, y }, { id: 'vicas', name: 'vicas' });

  it('is the one monster on the guard profile, which holds back to stay by its allies', () => {
    expect(Object.values(campaign().monsters).filter((m) => m.profile === 'guard').map((m) => m.id)).toEqual(['shieldbearer']);
    expect(tuning().ai.profiles.guard.stickToAllies).toBeGreaterThan(0);
  });

  it('with no hero in reach it moves to stay close to an ally, where a Skeleton Soldier would rush on', () => {
    const near = (id: string) => {
      const me = mon(id, 5, 3);
      const ally = mon('skeleton-archer', 2, 3);
      me.mana = 0; // nothing to cast: it can only move
      const s = createBattleFromUnits({ width: 20, height: 8, units: [me, ally, vicas(10, 3)] });
      const pick = choose(s, me.id);
      const dest = pick.moveTo ?? { x: me.x, y: me.y };
      return Math.abs(dest.x - ally.x) + Math.abs(dest.y - ally.y);
    };
    expect(near('shieldbearer')).toBeLessThan(near('skeleton-soldier'));
  });

  it('casts Shield Ally (3 of its 6 Mana) on a threatened ally, twice at most', () => {
    const sb = mon('shieldbearer', 3, 3);
    const front = mon('skeleton-soldier', 5, 3);
    const s = createBattleFromUnits({ width: 12, height: 8, units: [sb, front, vicas(7, 3)] });
    const pick = choose(s, sb.id);
    expect(pick.ability).toBe('shield-ally');
    expect(sb.mana).toBe(6);
    expect(getAbility('shield-ally').cost * 2).toBe(sb.maxMana);
  });
});
