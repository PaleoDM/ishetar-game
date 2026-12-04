/**
 * The original's items (D-210, D-148), its five accessories, the +1 Damage Rune and Chapter 1's drop table (D-211, systems-spec 4 and 5),
 * run against content/ishetar itself.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { getDropTable, getEncounter, getGear, getItem, getMonster, getRune } from '../campaign';
import { useTestCampaign } from '../campaign/testing';
import {
  type Action,
  type BattleState,
  type Unit,
  applyCondition,
  concludeBattle,
  createBattle,
  createBattleFromUnits,
  createHeroUnit,
  createMonsterUnit,
  formatDice,
  newHeroProgress,
  resolveAction,
  rollDrops,
  scriptedRng,
  startRound,
  validateAction,
} from './index';
import { floatRng } from './testkit';

beforeAll(() => void useTestCampaign('ishetar'));

const H = (id: string, level: number, x: number, y: number, gear: string | null = null, rune: string | null = null): Unit => createHeroUnit({ ...newHeroProgress(id, level), gear, rune }, { x, y }, { id, name: id[0].toUpperCase() + id.slice(1) });
const M = (id: string, x: number, y: number, name = id): Unit => createMonsterUnit(id, { x, y }, { id: name, name });
const arena = (units: Unit[]): BattleState => createBattleFromUnits({ width: 12, height: 9, units });
const cast = (abilityId: string, target?: { x: number; y: number }): Action => ({ type: 'ability', abilityId, ...(target ? { target } : {}) });
const use = (itemId: string, targetId?: string): Action => ({ type: 'item', itemId, ...(targetId ? { targetId } : {}) });

describe('the four consumables, as the original has them', () => {
  it('the Healing Potion heals 2d4 and revives the fallen', () => {
    expect(getItem('potion')).toMatchObject({ name: 'Healing Potion', revives: true });
    expect(formatDice(getItem('potion').heal!)).toBe('2d4');
    const vicas = H('vicas', 1, 3, 4);
    const lyra = H('lyra', 1, 3, 5);
    lyra.hp = 0;
    lyra.knockedOut = true;
    const s = arena([vicas, lyra, M('lemure', 9, 8)]);
    s.bag.potion = 2;
    const r = resolveAction(s, 'vicas', use('potion', 'lyra'), scriptedRng([3, 4]));
    expect(r.ok).toBe(true);
    expect(r.targets[0]).toMatchObject({ healed: 7, revived: true });
    expect(lyra.hp).toBe(7);
    expect(lyra.knockedOut).toBe(false);
    expect(s.bag.potion).toBe(1);
  });

  it('Distilled Dendritium restores 2d4 Mana or Ki', () => {
    expect(getItem('ether').name).toBe('Distilled Dendritium');
    expect(formatDice(getItem('ether').restoreMana!)).toBe('2d4');
    const lyra = H('lyra', 1, 3, 4);
    lyra.mana = 0;
    const s = arena([lyra, M('lemure', 9, 8)]);
    s.bag.ether = 1;
    const r = resolveAction(s, 'lyra', use('ether'), scriptedRng([2, 3]));
    expect(r.ok).toBe(true);
    expect(lyra.mana).toBe(5);
    const vicas = H('vicas', 1, 3, 5);
    vicas.mana = 1; // Vicas's pool is Ki: the same item
    const s2 = arena([vicas, M('lemure', 9, 8)]);
    s2.bag.ether = 1;
    resolveAction(s2, 'vicas', use('ether'), scriptedRng([4, 4]));
    expect(vicas.mana).toBe(vicas.maxMana); // capped at the pool
  });

  it('the Antidote cures poison and nothing else', () => {
    const vicas = H('vicas', 1, 3, 4);
    const s = arena([vicas, M('lemure', 9, 8)]);
    s.bag.antidote = 2;
    expect(validateAction(s, 'vicas', use('antidote'))).toMatch(/nothing to cleanse/);
    applyCondition(vicas, 'poisoned', 3, false, 2);
    applyCondition(vicas, 'exposed', 3, false);
    resolveAction(s, 'vicas', use('antidote'), scriptedRng([]));
    expect(vicas.conditions.map((c) => c.id)).toEqual(['exposed']);
  });

  it('Celestial Tears cure every debuff, never a buff (D-261)', () => {
    expect(getItem('celestial-tears')).toMatchObject({ name: 'Celestial Tears', rarity: 'rare' });
    const vicas = H('vicas', 1, 3, 4);
    const s = arena([vicas, M('lemure', 9, 8)]);
    s.bag['celestial-tears'] = 1;
    applyCondition(vicas, 'poisoned', 3, false, 2);
    applyCondition(vicas, 'held', 2, false);
    applyCondition(vicas, 'barkskin', 3, false);
    const r = resolveAction(s, 'vicas', use('celestial-tears'), scriptedRng([]));
    expect(r.ok).toBe(true);
    expect([...r.targets[0].conditionsRemoved].sort()).toEqual(['held', 'poisoned']);
    expect(vicas.conditions.map((c) => c.id)).toEqual(['barkskin']);
  });
});

describe('the five accessories, each in the single gear slot', () => {
  it('are the original\'s, with its numbers', () => {
    const traits = (id: string) => getGear(id).traits;
    expect(traits('ambushers-ring')).toEqual([{ kind: 'first-attack-bonus', amount: 2 }]);
    expect(traits('healers-pendant')).toEqual([{ kind: 'first-heal-bonus', amount: 1 }]);
    expect(traits('wardstone')).toEqual([{ kind: 'first-save-bonus', amount: 2 }]);
    expect(traits('swift-anklet')).toEqual([{ kind: 'initiative-bonus', amount: 2 }]);
    expect(traits('bloodstone')).toEqual([{ kind: 'first-kill-heal', amount: 2 }]);
  });

  it('Ambusher\'s Ring: +2 Attack on the first attack of the battle, and only the first', () => {
    const plain = H('vicas', 1, 3, 4);
    const ringed = H('vicas', 1, 3, 4, 'ambushers-ring');
    const swing = (u: Unit) => {
      const foe = M('lemure', 4, 4);
      foe.hp = foe.maxHp = 40;
      const s = arena([u, foe]);
      // d20 5: Vicas's Attack plus 5 against a Defense of 12 misses by one without the ring, hits with it
      const first = resolveAction(s, u.id, cast('punch', foe), scriptedRng([5, 3]));
      const second = resolveAction(s, u.id, cast('punch', foe), scriptedRng([5, 3]));
      return { first, second };
    };
    const a = swing(plain);
    const b = swing(ringed);
    const bonus = b.first.targets[0].roll!.modifier - a.first.targets[0].roll!.modifier;
    expect(bonus).toBe(2);
    expect(b.second.targets[0].roll!.modifier).toBe(a.second.targets[0].roll!.modifier); // spent
    expect(b.first.gear).toEqual([{ unitId: 'vicas', gearId: 'ambushers-ring', kind: 'first-attack-bonus', amount: 2 }]);
    expect(b.second.gear).toEqual([]);
    expect(ringed.spent).toEqual(['first-attack-bonus']);
  });

  it('Ambusher\'s Ring is for attacks: a spell does not spend it', () => {
    const rooker = H('rooker', 1, 3, 4, 'ambushers-ring');
    const foe = M('lemure', 5, 4);
    resolveAction(arena([rooker, foe]), 'rooker', cast('eldritch-blast', foe), scriptedRng([5, 3]));
    expect(rooker.spent).toEqual([]);
  });

  it('Healer\'s Pendant: +1 on the first heal of the battle, a spell or a potion', () => {
    const heal = (gear: string | null) => {
      const lyra = H('lyra', 1, 3, 4, gear);
      const vicas = H('vicas', 1, 4, 4);
      vicas.hp = 1;
      vicas.maxHp = 100; // room for both heals
      const s = arena([lyra, vicas, M('lemure', 9, 8)]);
      const first = resolveAction(s, 'lyra', cast('cure-light-wounds', vicas), scriptedRng([3, 4]));
      const second = resolveAction(s, 'lyra', cast('cure-light-wounds', vicas), scriptedRng([3, 4]));
      return { first: first.targets[0].healed, second: second.targets[0].healed, r: first, lyra };
    };
    const plain = heal(null);
    const pendant = heal('healers-pendant');
    expect(pendant.first).toBe(plain.first + 1);
    expect(pendant.second).toBe(plain.second);
    expect(pendant.r.gear).toEqual([{ unitId: 'lyra', gearId: 'healers-pendant', kind: 'first-heal-bonus', amount: 1 }]);
    // a potion never uses it, and leaves it for the first ability heal (D-261, as in the original)
    const lyra = H('lyra', 1, 3, 4, 'healers-pendant');
    lyra.hp = 1;
    const s = arena([lyra, M('lemure', 9, 8)]);
    s.bag.potion = 1;
    const r = resolveAction(s, 'lyra', use('potion'), scriptedRng([2, 2]));
    expect(r.targets[0].healed).toBe(4);
    expect(r.gear).toEqual([]);
    expect(lyra.spent).toEqual([]);
  });

  it('Wardstone: +2 Resilience on the first save of the battle, and only the first', () => {
    const save = (gear: string | null) => {
      const vicas = H('vicas', 1, 3, 4, gear);
      const mage = M('ogre-mage', 5, 4);
      const s = arena([vicas, mage]);
      const first = resolveAction(s, 'ogre-mage', cast('hold', vicas), scriptedRng([5, 2]));
      const second = resolveAction(s, 'ogre-mage', cast('hold', vicas), scriptedRng([5, 2]));
      return { first: first.targets[0].roll!, second: second.targets[0].roll!, vicas };
    };
    const plain = save(null);
    const ward = save('wardstone');
    expect(ward.first.modifier - plain.first.modifier).toBe(2);
    expect(ward.second.modifier).toBe(plain.second.modifier);
    expect(ward.vicas.spent).toEqual(['first-save-bonus']);
  });

  it('Wardstone is not spent by an attack, which rolls no save', () => {
    const vicas = H('vicas', 1, 3, 4, 'wardstone');
    const s = arena([vicas, M('lemure', 4, 4)]);
    resolveAction(s, 'lemure', cast('slam', vicas), scriptedRng([15, 2]));
    expect(vicas.spent).toEqual([]);
  });

  it('Swift Anklet: +2 to initiative rolls', () => {
    const wearer = H('vicas', 1, 3, 4, 'swift-anklet');
    const other = H('lyra', 1, 3, 5);
    const s = arena([wearer, other, M('lemure', 9, 8)]);
    const order = startRound(s, scriptedRng([10, 10, 10]));
    const entry = (id: string) => order.find((e) => e.unitId === id)!;
    expect(entry('vicas').total - entry('vicas').natural).toBe(wearer.speed + 2);
    expect(entry('vicas').text).toContain(`+${wearer.speed + 2}`);
    expect(entry('lyra').total - entry('lyra').natural).toBe(other.speed);
  });

  it('Bloodstone: heals 2 HP on the first killing blow of the battle, and only the first', () => {
    const vicas = H('vicas', 1, 3, 4, 'bloodstone');
    vicas.hp = 3;
    const a = M('lemure', 4, 4, 'a');
    const b = M('lemure', 3, 5, 'b');
    a.hp = b.hp = 1;
    const s = arena([vicas, a, b, M('lemure', 11, 8, 'far')]);
    const first = resolveAction(s, 'vicas', cast('punch', a), scriptedRng([15, 5]));
    expect(first.knockedOut).toEqual(['a']);
    expect(vicas.hp).toBe(5);
    expect(first.gear).toEqual([{ unitId: 'vicas', gearId: 'bloodstone', kind: 'first-kill-heal', amount: 2 }]);
    const second = resolveAction(s, 'vicas', cast('punch', b), scriptedRng([15, 5]));
    expect(second.knockedOut).toEqual(['b']);
    expect(vicas.hp).toBe(5);
    expect(second.gear).toEqual([]);
  });

  it('a fresh battle gives the gear back: each hero unit starts with nothing spent', () => {
    expect(H('vicas', 1, 0, 0, 'bloodstone').spent).toEqual([]);
  });
});

describe('the +1 Damage Rune', () => {
  it('is in the rune slot and adds +1 to every damage roll', () => {
    expect(getRune('damage-rune')).toMatchObject({ name: '+1 Damage Rune', stat: 'damage', amount: 1 });
    const hit = (rune: string | null) => {
      const vicas = H('vicas', 1, 3, 4, null, rune);
      const foe = M('lemure', 4, 4);
      foe.hp = foe.maxHp = 40;
      return { vicas, r: resolveAction(arena([vicas, foe]), 'vicas', cast('punch', foe), scriptedRng([15, 4])) };
    };
    const plain = hit(null);
    const runed = hit('damage-rune');
    expect(runed.r.targets[0].damage).toBe(plain.r.targets[0].damage + 1);
    expect(runed.vicas.damageBonus).toBe(1);
    expect(runed.vicas.attack).toBe(plain.vicas.attack); // a damage rune changes no stat
    expect(runed.r.readouts.join(' ')).toContain('+ 1 rune');
  });

  it('adds to a spell\'s damage before a passed save halves it', () => {
    const rooker = H('rooker', 1, 3, 4, null, 'damage-rune');
    const foe = M('lemure', 5, 4);
    foe.hp = foe.maxHp = 40;
    const failed = resolveAction(arena([rooker, foe]), 'rooker', cast('eldritch-blast', foe), scriptedRng([1, 6]));
    expect(failed.targets[0].damage).toBe(7);
  });
});

describe('Chapter 1\'s drops (D-211)', () => {
  const table = () => getDropTable('chapter-1-drops');

  it('one table, with the original\'s weights: potion 22, dendritium 18, antidote 12, tears 8, each accessory 5', () => {
    const w = Object.fromEntries(table().entries.map((e) => [e.itemId ?? e.gearId, e.weight]));
    expect(w).toEqual({ potion: 22, ether: 18, antidote: 12, 'celestial-tears': 8, 'ambushers-ring': 5, 'healers-pendant': 5, wardstone: 5, 'swift-anklet': 5, bloodstone: 5 });
  });

  it('every Chapter 1 enemy uses it, and each fight gives each enemy its own chance', () => {
    const expected: Record<string, Record<string, number>> = {
      'south-gate': { lemure: 0.1, imp: 0.15, 'spined-devil': 0.5 },
      'ogre-toll': { ogre: 0.25, 'ogre-crossbow': 0.25, 'ogre-mage': 0.25 },
      'oracles-shrine': { vessan: 1, 'divine-wisp': 0.15 },
      'hellhound-den': { hellhound: 0.5, 'death-dog': 0.25 },
      'maple-tree': { 'divine-wisp': 0.2, 'divine-wisp-dark': 0.2 },
    };
    for (const [enc, chances] of Object.entries(expected)) {
      const e = getEncounter(enc);
      for (const en of e.enemies) {
        expect(getMonster(en.monster).drops, `${en.monster} in ${enc}`).toBe('chapter-1-drops');
        expect(en.dropChance, `${en.monster} in ${enc}`).toBe(chances[en.monster]);
      }
    }
  });

  it("Chapter 2's fights set their own chances too, so each averages near 1.5 drops like Chapter 1's (D-393)", () => {
    for (const enc of ['great-pike-ambush', 'helm-faced-pool', 'braided-spear', 'breached-hollow']) {
      const e = getEncounter(enc);
      for (const en of e.enemies) expect(en.dropChance, `${en.monster} in ${enc}`).toBeDefined();
      const sum = e.enemies.reduce((n, en) => n + (en.dropChance ?? 0), 0);
      expect(sum, enc).toBeGreaterThanOrEqual(1.4);
      expect(sum, enc).toBeLessThanOrEqual(1.6);
    }
    // fight 5 drops nothing from its devils: its reward is the rune, given by the story (D-354)
    expect(getEncounter('great-pike-release').enemies.every((en) => !getMonster(en.monster).drops)).toBe(true);
  });

  const downed = (monsters: string[], chance?: number): BattleState => {
    const foes = monsters.map((m, i) => {
      const u = M(m, 5 + i, 3, `${m}-${i}`);
      u.hp = 0;
      u.knockedOut = true;
      if (chance !== undefined) u.dropChance = chance;
      return u;
    });
    const s = arena([H('vicas', 1, 0, 0), ...foes]);
    s.outcome = 'victory';
    return s;
  };

  it('an enemy that rolls under its chance drops from the table, by weight', () => {
    // the float draws: first the chance roll, then the weighted pick (r * 85 over the table's total weight of 85)
    const seq = (...v: number[]) => {
      let i = 0;
      return { ...floatRng(0), float: () => v[i++ % v.length] };
    };
    const pick = (r: number) => rollDrops(downed(['lemure'], 1), seq(0, r)).drops[0];
    expect(pick(0)).toMatchObject({ itemId: 'potion' });
    expect(pick(22.5 / 85)).toMatchObject({ itemId: 'ether' });
    expect(pick(40.5 / 85)).toMatchObject({ itemId: 'antidote' });
    expect(pick(52.5 / 85)).toMatchObject({ itemId: 'celestial-tears' });
    expect(pick(60.5 / 85)).toMatchObject({ itemId: 'ambushers-ring', gear: true });
    expect(pick(84.9 / 85)).toMatchObject({ itemId: 'bloodstone', gear: true });
  });

  it('a piece of gear the party has leaves the table: no duplicates', () => {
    const owned = ['ambushers-ring', 'healers-pendant', 'wardstone', 'swift-anklet'];
    // every roll that would have picked gear now lands on Bloodstone, the one left; a roll for consumables is unchanged
    const s = (r: number) => ({ ...floatRng(0), float: (() => { let i = 0; return () => [0, r][i++ % 2]; })() });
    expect(rollDrops(downed(['lemure'], 1), s(0.99), 0, owned).drops[0]).toMatchObject({ itemId: 'bloodstone' });
    expect(rollDrops(downed(['lemure'], 1), s(0.1), 0, owned).drops[0]).toMatchObject({ itemId: 'potion' });
    // all five owned: only consumables remain
    const all = [...owned, 'bloodstone'];
    for (const r of [0, 0.3, 0.7, 0.99]) expect(rollDrops(downed(['lemure'], 1), s(r), 0, all).drops[0].gear).toBeUndefined();
    // a hero already wearing a piece counts, and two enemies in one battle cannot both drop the same piece
    const wearing = downed(['lemure']);
    wearing.units[0].gear = 'bloodstone';
    expect(rollDrops(wearing, s(0.99), 0, owned).drops.every((d) => d.itemId !== 'bloodstone')).toBe(true);
    const twin = rollDrops(downed(['lemure', 'lemure'], 1), s(0.99), 0, owned);
    expect(twin.drops.map((d) => d.itemId)).toEqual(['bloodstone', expect.not.stringMatching(/^bloodstone$/)]);
  });

  it('every battle drops at least one thing, and a lean battle makes the next likelier (D-053)', () => {
    const lean = rollDrops(downed(['lemure', 'lemure', 'imp']), floatRng(0.99));
    expect(lean.drops).toHaveLength(1);
    expect(lean.drops[0].guaranteed).toBe(true);
    expect(lean.nextBattleBonus).toBeGreaterThan(0);
    // the sure drop comes from the enemy most likely to have dropped: the spined devil at 50%
    const s = downed(['lemure', 'imp', 'spined-devil']);
    s.units[1].dropChance = 0.1;
    s.units[2].dropChance = 0.15;
    s.units[3].dropChance = 0.5;
    expect(rollDrops(s, floatRng(0.99)).drops[0].fromUnitId).toBe('spined-devil-2');
    // Vessan is a sure 100%, even once the pity bonus is capped
    expect(rollDrops(downed(['vessan'], 1), floatRng(0.99), 0.5).drops[0].guaranteed).toBe(false);
  });

  it('gear that drops comes back from concludeBattle for the party\'s gear pool, not the bag', () => {
    const s = downed(['lemure'], 1);
    const c = concludeBattle(s, { ...floatRng(0), float: (() => { let i = 0; return () => [0, 0.99][i++ % 2]; })() }, 0, []);
    expect(c.gear).toEqual(['bloodstone']);
    expect(c.drops[0]).toMatchObject({ itemId: 'bloodstone', gear: true });
    expect(c.bag.bloodstone).toBeUndefined();
  });

  it('the five real battles build with each enemy\'s chance on its unit', () => {
    const enc = getEncounter('south-gate');
    const s = createBattle('south-gate', (enc.party ?? []).map((p) => newHeroProgress(p.hero, p.level)));
    const chance = (m: string) => s.units.find((u) => u.defId === m)!.dropChance;
    expect([chance('lemure'), chance('imp'), chance('spined-devil')]).toEqual([0.1, 0.15, 0.5]);
  });
});
