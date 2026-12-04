/**
 * THE ORIGINAL'S HEROES AND ABILITIES ON THE ENGINE (D-208): the building blocks they needed, run against content/ishetar itself.
 * Rolled durations, Hide and Hidden, Expose Weakness, Barkskin, Hold, Poison, Entangle's zone, Restoration, Azrael's two actions,
 * the level-up refill, and the rules D-043, D-045 and D-050 that D-208 leaves as they were.
 *
 * Roll order inside resolveAction, per target: the d20 first, then the damage dice, then bonus dice, then a rolled duration, then a rolled magnitude.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { getAbility } from '../campaign';
import { useTestCampaign } from '../campaign/testing';
import {
  createBattleFromUnits,
  createHeroUnit,
  createMonsterUnit,
  createRng,
  endTurn,
  grantXp,
  heroProgressFromUnit,
  moveUnit,
  newHeroProgress,
  resolveAction,
  scriptedRng,
  startNextTurn,
  startRound,
  triggerZonesAtTurnStart,
  validateAction,
} from './index';
import type { Action, BattleState, Unit } from './types';

beforeAll(() => void useTestCampaign('ishetar'));

const H = (id: string, level: number, x: number, y: number, name = id): Unit => createHeroUnit(newHeroProgress(id, level), { x, y }, { id: name, name });
const M = (id: string, x: number, y: number, name = id): Unit => createMonsterUnit(id, { x, y }, { id: name, name });
const arena = (units: Unit[], width = 12, height = 9): BattleState => createBattleFromUnits({ width, height, units });
const cast = (abilityId: string, target?: { x: number; y: number }): Action => ({ type: 'ability', abilityId, ...(target ? { target } : {}) });
const cond = (u: Unit, id: string) => u.conditions.find((c) => c.id === id);
/** Open a turn for a unit by hand (no initiative), so a test can use the turn rules. */
const openTurn = (s: BattleState, u: Unit) => {
  s.turn = { unitId: u.id, moved: false, acted: false, actions: 0 };
};

describe('rolled durations, with a fixed shorter one on a passed save (Hold)', () => {
  it('a failed save holds for the rolled 1d4', () => {
    const rooker = H('rooker', 1, 3, 4);
    const lemure = M('lemure', 4, 4);
    const s = arena([rooker, lemure]);
    const r = resolveAction(s, 'rooker', cast('hold', lemure), scriptedRng([5, 3])); // save d20 5 + 0 < 13, then 1d4 = 3
    expect(r.targets[0].outcome).toBe('fail');
    expect(cond(lemure, 'held')?.turns).toBe(3);
    expect(r.readouts.some((l) => l.includes('1d4 = 3 turns'))).toBe(true);
    expect(rooker.mana).toBe(6); // Hold costs 4
  });

  it('a passed save holds for exactly 1 turn and rolls no duration', () => {
    const rooker = H('rooker', 1, 3, 4);
    const lemure = M('lemure', 4, 4);
    const s = arena([rooker, lemure]);
    const rng = scriptedRng([15, 4]); // save 15 + 0 >= 13; the 4 would be a duration, and must stay in the queue
    const r = resolveAction(s, 'rooker', cast('hold', lemure), rng);
    expect(r.targets[0].outcome).toBe('saved');
    expect(cond(lemure, 'held')?.turns).toBe(1);
    expect(rng.remaining()).toBe(1);
  });

  it('a held unit loses its turns, one for each turn it is held', () => {
    const rooker = H('rooker', 1, 0, 0);
    const lemure = M('lemure', 5, 5);
    const s = arena([rooker, lemure]);
    resolveAction(s, 'rooker', cast('hold', { x: 1, y: 0 }), scriptedRng([1])); // nobody there: nothing happens, Hold still costs
    lemure.conditions.push({ id: 'held', turns: 2, magnitude: 0 });
    const rng = createRng('held');
    const skipped: string[] = [];
    for (let i = 0; i < 6; i++) {
      const t = startNextTurn(s, rng);
      for (const e of t.events) if (e.type === 'skipped' && e.reason === 'condition') skipped.push(e.unitId);
    }
    expect(skipped).toEqual(['lemure', 'lemure']);
  });
});

describe('Poison: 1d4 a turn for 1d6 turns, or 2 on a passed save', () => {
  it('rolls the duration and the damage once, and keeps both', () => {
    const vicas = H('vicas', 3, 3, 4);
    const lemure = M('lemure', 5, 4);
    lemure.hp = lemure.maxHp = 99;
    const s = arena([vicas, lemure]);
    const r = resolveAction(s, 'vicas', cast('poison', lemure), scriptedRng([2, 4, 3])); // save 2 fails; 1d6 = 4 turns; 1d4 = 3 a turn
    expect(r.targets[0].outcome).toBe('fail');
    expect(cond(lemure, 'poisoned')).toMatchObject({ turns: 4, magnitude: 3 });
    expect(vicas.mana).toBe(vicas.maxMana - 2);
    // it ticks for 3 at the start of each of the lemure's turns
    const rng = createRng('poison');
    const dots: number[] = [];
    for (let i = 0; i < 12; i++) for (const e of startNextTurn(s, rng).events) if (e.type === 'dot') dots.push(e.damage);
    expect(dots).toEqual([3, 3, 3, 3]);
    expect(lemure.hp).toBe(99 - 12);
    expect(cond(lemure, 'poisoned')).toBeUndefined();
  });

  it('a passed save poisons for 2 turns', () => {
    const vicas = H('vicas', 3, 3, 4);
    const lemure = M('lemure', 5, 4);
    const s = arena([vicas, lemure]);
    resolveAction(s, 'vicas', cast('poison', lemure), scriptedRng([19, 2])); // save 19 passes; 1d4 = 2 a turn
    expect(cond(lemure, 'poisoned')).toMatchObject({ turns: 2, magnitude: 2 });
  });
});

describe('Hide and Hidden', () => {
  const duel = () => {
    const azrael = H('azrael', 3, 3, 4);
    const lemure = M('lemure', 4, 4);
    lemure.hp = lemure.maxHp = 40;
    return { s: arena([azrael, lemure]), azrael, lemure };
  };

  it('lasts until it is broken: it never counts down', () => {
    const { s, azrael } = duel();
    const r = resolveAction(s, 'azrael', cast('hide'), scriptedRng([]));
    expect(r.ok).toBe(true);
    expect(cond(azrael, 'hidden')).toBeDefined();
    expect(azrael.mana).toBe(0); // free, and Azrael has no pool
    for (let i = 0; i < 6; i++) {
      s.turn = { unitId: 'azrael', moved: false, acted: false, actions: 0 };
      endTurn(s);
    }
    expect(cond(azrael, 'hidden')).toBeDefined();
  });

  it('shifts Defense by 2, and the attack against it shows 16', () => {
    const { s, azrael } = duel();
    resolveAction(s, 'azrael', cast('hide'), scriptedRng([]));
    const r = resolveAction(s, 'lemure', cast('slam', azrael), scriptedRng([13, 1])); // lemure Attack +3: 16 vs Defense 14 + 2 = 16 hits
    expect(r.targets[0].roll?.targetNumber).toBe(16);
    expect(r.targets[0].outcome).toBe('hit');
  });

  it('cannot be used while already hidden', () => {
    const { s } = duel();
    resolveAction(s, 'azrael', cast('hide'), scriptedRng([]));
    expect(validateAction(s, 'azrael', cast('hide'))).toBe('Not while Hidden');
  });

  it('Psychic Dagger adds 1d10 while hidden, and attacking breaks Hidden', () => {
    const { s, azrael, lemure } = duel();
    resolveAction(s, 'azrael', cast('hide'), scriptedRng([]));
    const r = resolveAction(s, 'azrael', cast('psychic-dagger', lemure), scriptedRng([15, 2, 7])); // hit; 1d6 = 2; 1d10 = 7
    expect(r.targets[0].outcome).toBe('hit');
    expect(r.targets[0].damage).toBe(9);
    expect(cond(azrael, 'hidden')).toBeUndefined();
    expect(r.userLost).toEqual(['hidden']);
    // out of hiding the dagger is the plain 1d6
    const r2 = resolveAction(s, 'azrael', cast('psychic-dagger', lemure), scriptedRng([15, 2]));
    expect(r2.targets[0].damage).toBe(2);
  });

  it('taking damage breaks Hidden, and a miss against it does not', () => {
    const { s, azrael } = duel();
    resolveAction(s, 'azrael', cast('hide'), scriptedRng([]));
    resolveAction(s, 'lemure', cast('slam', azrael), scriptedRng([5, 1])); // 5 + 3 = 8 misses
    expect(cond(azrael, 'hidden')).toBeDefined();
    resolveAction(s, 'lemure', cast('slam', azrael), scriptedRng([19, 2])); // hits for 2
    expect(cond(azrael, 'hidden')).toBeUndefined();
  });

  it('does not carry out of the battle', () => {
    const { s, azrael } = duel();
    resolveAction(s, 'azrael', cast('hide'), scriptedRng([]));
    expect(heroProgressFromUnit(azrael).conditions).toEqual([]);
  });
});

describe('Expose Weakness: -2 Defense until the next attack against it', () => {
  const duel = () => {
    const azrael = H('azrael', 3, 3, 4);
    const rooker = H('rooker', 3, 3, 5);
    const ogre = M('ogre', 5, 4);
    ogre.hp = ogre.maxHp = 60;
    return { s: arena([azrael, rooker, ogre]), azrael, rooker, ogre };
  };

  it('lands without a roll and shifts Defense', () => {
    const { s, ogre } = duel();
    const r = resolveAction(s, 'azrael', cast('expose-weakness', ogre), scriptedRng([]));
    expect(r.ok).toBe(true);
    expect(r.targets[0].conditionsApplied[0].id).toBe('exposed');
    expect(r.targets[0].roll).toBeNull();
    expect(cond(ogre, 'exposed')).toBeDefined();
  });

  it('stays through turns, is not used up by a miss or by a spell, and ends on the first hit (which already counts the -2)', () => {
    const { s, ogre } = duel();
    resolveAction(s, 'azrael', cast('expose-weakness', ogre), scriptedRng([]));
    for (let i = 0; i < 4; i++) {
      s.turn = { unitId: 'ogre', moved: false, acted: false, actions: 0 };
      endTurn(s);
    }
    expect(cond(ogre, 'exposed')).toBeDefined();
    // a spell does not use it up (rooker's Eldritch Blast is a save)
    resolveAction(s, 'rooker', cast('eldritch-blast', ogre), scriptedRng([1, 3]));
    expect(cond(ogre, 'exposed')).toBeDefined();
    // a miss does not
    const miss = resolveAction(s, 'azrael', cast('psychic-dagger', ogre), scriptedRng([2, 1]));
    expect(miss.targets[0].outcome).toBe('miss');
    expect(cond(ogre, 'exposed')).toBeDefined();
    // Defense 11 - 2 = 9: Azrael needs 4 on the die, and 4 + 5 = 9 hits
    const hit = resolveAction(s, 'azrael', cast('psychic-dagger', ogre), scriptedRng([4, 3]));
    expect(hit.targets[0].roll?.targetNumber).toBe(9);
    expect(hit.targets[0].outcome).toBe('hit');
    expect(cond(ogre, 'exposed')).toBeUndefined();
    expect(hit.targets[0].conditionsEnded).toEqual(['exposed']);
  });
});

describe('Barkskin: +2 Defense for 1d4+2 turns', () => {
  it('rolls its duration and shifts Defense', () => {
    const thump = H('thump', 1, 3, 4);
    const lyra = H('lyra', 1, 4, 4);
    const s = arena([thump, lyra]);
    const r = resolveAction(s, 'thump', cast('barkskin', lyra), scriptedRng([3])); // 1d4 = 3, +2 = 5 turns
    expect(cond(lyra, 'barkskin')?.turns).toBe(5);
    expect(r.readouts.some((l) => l.includes('1d4+2 = 5 turns'))).toBe(true);
    expect(thump.mana).toBe(7);
    // Defense 16 + 2 = 18 against a lemure's attack roll
    const lemure = M('lemure', 5, 4);
    const s2 = arena([lyra, lemure]);
    const hit = resolveAction(s2, 'lemure', cast('slam', lyra), scriptedRng([20, 1]));
    expect(hit.targets[0].roll?.targetNumber).toBe(18);
  });
});

describe('Restoration removes every debuff, never a buff (the user, D-261; the original removed one)', () => {
  it('removes them all, and leaves Barkskin', () => {
    const lyra = H('lyra', 3, 3, 4);
    const vicas = H('vicas', 3, 4, 4);
    vicas.conditions.push({ id: 'poisoned', turns: 3, magnitude: 2 }, { id: 'held', turns: 2, magnitude: 0 }, { id: 'barkskin', turns: 3, magnitude: 1 });
    const s = arena([lyra, vicas]);
    const r = resolveAction(s, 'lyra', cast('restoration', vicas), scriptedRng([]));
    expect([...r.targets[0].conditionsRemoved].sort()).toEqual(['held', 'poisoned']);
    expect(vicas.conditions.map((c) => c.id)).toEqual(['barkskin']);
    expect(lyra.mana).toBe(lyra.maxMana - 3);
  });
});

describe("Entangle: a cross of vines that hurts, and difficult ground for 1d4 turns", () => {
  const field = () => {
    const thump = H('thump', 3, 3, 4);
    const a = M('lemure', 5, 4, 'a'); // the aim
    const b = M('lemure', 6, 4, 'b'); // in the cross
    const c = M('lemure', 6, 5, 'c'); // diagonal to the aim: outside the cross
    for (const m of [a, b, c]) m.hp = m.maxHp = 40;
    return { s: arena([thump, a, b, c]), thump, a, b, c };
  };

  it('hits the five tiles of a cross, half damage on a save, and places a zone for the rolled 1d4', () => {
    const { s, thump, a, b, c } = field();
    // a and b are in range; per target: save d20, then 1d6. a fails (3, dmg 5), b passes (19, dmg 4 -> 2). Then the zone's 1d4 = 3.
    const r = resolveAction(s, 'thump', cast('entangle', { x: 5, y: 4 }), scriptedRng([3, 5, 19, 4, 3]));
    expect(r.tiles).toHaveLength(5);
    expect(r.targets.map((t) => t.unitId).sort()).toEqual(['a', 'b']);
    expect(a.hp).toBe(35);
    expect(b.hp).toBe(38);
    expect(c.hp).toBe(40);
    expect(thump.mana).toBe(thump.maxMana - 4);
    expect(r.zonePlaced).toMatchObject({ zoneId: 'entangle', turns: 3 });
    expect(s.zones).toHaveLength(1);
    expect(r.readouts.some((l) => l.includes('1d4 = 3 turns'))).toBe(true);
  });

  it('is difficult ground, hurts a unit that enters it, and again when it starts a turn there', () => {
    const thump = H('thump', 3, 3, 4);
    const walker = M('lemure', 8, 4, 'walker');
    walker.hp = walker.maxHp = 40;
    const s = arena([thump, walker]);
    const r = resolveAction(s, 'thump', cast('entangle', { x: 5, y: 4 }), scriptedRng([2])); // nobody in the cross: only the zone's 1d4 = 2
    expect(r.zonePlaced?.turns).toBe(2);
    // two steps (7,4) then (6,4): 1 + 1 + 1 for the vines
    const m = moveUnit(s, 'walker', { x: 6, y: 4 }, scriptedRng([5, 4])); // zone save d20 5 fails (Magic 13), 1d6 = 4
    expect(m.cost).toBe(3);
    expect(m.zoneHits).toHaveLength(1);
    expect(m.zoneHits[0].outcome).toBe('fail');
    expect(walker.hp).toBe(36);
    // starting a turn inside hurts again; a passed save halves it
    const hits = triggerZonesAtTurnStart(s, walker, scriptedRng([19, 5]));
    expect(hits).toHaveLength(1);
    expect(hits[0].result.damage).toBe(2); // 5 halved
    expect(walker.hp).toBe(34);
  });

  it('a unit that is not in the zone is not hurt by it at the start of its turn, and a flyer ignores it', () => {
    const thump = H('thump', 3, 3, 4);
    const outside = M('lemure', 9, 4, 'outside');
    const imp = M('imp', 8, 4, 'imp');
    const s = arena([thump, outside, imp]);
    resolveAction(s, 'thump', cast('entangle', { x: 5, y: 4 }), scriptedRng([2]));
    expect(triggerZonesAtTurnStart(s, outside, scriptedRng([1, 6]))).toHaveLength(0);
    const m = moveUnit(s, 'imp', { x: 6, y: 4 }, scriptedRng([1, 6]));
    expect(m.zoneHits).toHaveLength(0);
    expect(m.cost).toBe(2);
  });

  it("expires after its rolled turns, counted on its caster's own turns", () => {
    const { s, thump } = field();
    openTurn(s, thump);
    resolveAction(s, 'thump', cast('entangle', { x: 5, y: 4 }), scriptedRng([19, 1, 19, 1, 2])); // 1d4 = 2
    expect(s.zones[0].turnsLeft).toBe(2);
    endTurn(s); // the turn it was cast on does not count
    expect(s.zones[0].turnsLeft).toBe(2);
    openTurn(s, thump);
    endTurn(s);
    expect(s.zones[0].turnsLeft).toBe(1);
    openTurn(s, thump);
    const ev = endTurn(s);
    expect(s.zones).toHaveLength(0);
    expect(ev.some((e) => e.type === 'zone-expired')).toBe(true);
  });
});

describe("Azrael's two actions if he doesn't move", () => {
  it('can act twice when he stands still, but not a third time', () => {
    const azrael = H('azrael', 3, 3, 4);
    const lemure = M('lemure', 4, 4);
    lemure.hp = lemure.maxHp = 40;
    const s = arena([azrael, lemure]);
    openTurn(s, azrael);
    expect(resolveAction(s, 'azrael', cast('psychic-dagger', lemure), scriptedRng([15, 2])).ok).toBe(true);
    expect(s.turn?.acted).toBe(false);
    expect(resolveAction(s, 'azrael', cast('psychic-dagger', lemure), scriptedRng([15, 2])).ok).toBe(true);
    expect(s.turn?.acted).toBe(true);
    expect(validateAction(s, 'azrael', cast('psychic-dagger', lemure))).toMatch(/already acted/);
  });

  it('gets one action when he moves first', () => {
    const azrael = H('azrael', 3, 3, 4);
    const lemure = M('lemure', 6, 4);
    const s = arena([azrael, lemure]);
    openTurn(s, azrael);
    expect(moveUnit(s, 'azrael', { x: 4, y: 4 }, scriptedRng([])).ok).toBe(true);
    expect(resolveAction(s, 'azrael', cast('psychic-dagger', lemure), scriptedRng([15, 2])).ok).toBe(true);
    expect(s.turn?.acted).toBe(true);
  });
});

describe('a level-up fully refills (D-208)', () => {
  it('refills HP and Ki for Vicas, HP and Mana for the others', () => {
    const vicas = createHeroUnit({ ...newHeroProgress('vicas', 1), hp: 2, mana: 0 }, { x: 0, y: 0 });
    const ups = grantXp(vicas, 100);
    expect(ups[0]).toMatchObject({ from: 1, to: 2 });
    expect(vicas.maxHp).toBe(18);
    expect(vicas.hp).toBe(18);
    expect(vicas.maxMana).toBe(6);
    expect(vicas.mana).toBe(6);
    const lyra = createHeroUnit({ ...newHeroProgress('lyra', 2), hp: 1, mana: 1 }, { x: 0, y: 0 });
    grantXp(lyra, 100);
    expect([lyra.hp, lyra.mana]).toEqual([20, 14]); // level 3 (D-280, D-281)
  });

  it('does not wake a knocked-out hero', () => {
    const rooker = createHeroUnit({ ...newHeroProgress('rooker', 1), hp: 0, knockedOut: true }, { x: 0, y: 0 });
    grantXp(rooker, 100);
    expect(rooker.hp).toBe(0);
    expect(rooker.knockedOut).toBe(true);
    expect(rooker.mana).toBe(rooker.maxMana);
  });
});

describe('the rules D-208 leaves as they were', () => {
  it('a natural 20 counts the damage dice at their maximum and rolls them again (D-043)', () => {
    const vicas = H('vicas', 1, 3, 4);
    const lemure = M('lemure', 4, 4);
    lemure.hp = lemure.maxHp = 40;
    const s = arena([vicas, lemure]);
    const r = resolveAction(s, 'vicas', cast('punch', lemure), scriptedRng([20, 6])); // crit: 10 + 6
    expect(r.targets[0].outcome).toBe('crit');
    expect(r.targets[0].damage).toBe(16);
  });

  it('a spell cannot crit: a natural 20 on the save is just a save (D-043)', () => {
    const lyra = H('lyra', 1, 3, 4);
    const lemure = M('lemure', 4, 4);
    lemure.hp = lemure.maxHp = 40;
    const s = arena([lyra, lemure]);
    const r = resolveAction(s, 'lyra', cast('sacred-flame', lemure), scriptedRng([1, 6])); // failed save, 1d6 = 6
    expect(r.targets[0].outcome).toBe('fail');
    expect(r.targets[0].damage).toBe(6);
    expect(r.targets[0].roll?.crit).toBe(false);
    const r2 = resolveAction(s, 'lyra', cast('sacred-flame', lemure), scriptedRng([20, 6]));
    expect(r2.targets[0].outcome).toBe('saved');
    expect(r2.targets[0].damage).toBe(3); // half of 6
    expect(r2.targets[0].roll?.crit).toBe(false);
  });

  it('a passed save takes half damage, and never less than 1', () => {
    const rooker = H('rooker', 1, 3, 4);
    const lemure = M('lemure', 4, 4);
    lemure.hp = lemure.maxHp = 40;
    const s = arena([rooker, lemure]);
    const r = resolveAction(s, 'rooker', cast('eldritch-blast', lemure), scriptedRng([19, 1])); // 1d10 = 1: half is 0, minimum 1
    expect(r.targets[0].damage).toBe(1);
  });

  it('initiative is d20 + Speed, re-rolled every round (D-045)', () => {
    const rooker = H('rooker', 1, 0, 0); // Speed +2
    const lemure = M('lemure', 5, 5); // Speed +0
    const s = arena([rooker, lemure]);
    const first = startRound(s, scriptedRng([10, 15]));
    expect(first.map((e) => [e.unitId, e.total])).toEqual([['lemure', 15], ['rooker', 12]]);
    const second = startRound(s, scriptedRng([20, 1]));
    expect(second.map((e) => [e.unitId, e.total])).toEqual([['rooker', 22], ['lemure', 1]]);
    expect(s.round).toBe(2);
  });

  it('a unit at 0 HP is knocked out, and any heal revives it (D-050)', () => {
    const lyra = H('lyra', 1, 3, 4);
    const vicas = H('vicas', 1, 4, 4);
    const lemure = M('lemure', 5, 4);
    const s = arena([lyra, vicas, lemure]);
    vicas.hp = 1;
    resolveAction(s, 'lemure', cast('slam', vicas), scriptedRng([19, 4]));
    expect(vicas.knockedOut).toBe(true);
    expect(vicas.hp).toBe(0);
    const r = resolveAction(s, 'vicas', { type: 'ability', abilityId: 'healing-hands', target: { x: 4, y: 4 } }, scriptedRng([1]));
    expect(r.ok).toBe(false); // a knocked-out hero cannot act
    const heal = resolveAction(s, 'lyra', cast('cure-light-wounds', vicas), scriptedRng([1]));
    expect(heal.targets[0].revived).toBe(true);
    expect(vicas.knockedOut).toBe(false);
    expect(vicas.hp).toBe(6); // 1d8 + Lyra's Resilience 5 at level 1 (D-253)
  });

  it('every ability the five heroes learn through level 4 exists, and heroes have two at level 1 and the third at level 3', () => {
    for (const id of ['punch', 'healing-hands', 'poison', 'psychic-dagger', 'hide', 'expose-weakness', 'sacred-flame', 'cure-light-wounds', 'restoration', 'shillelagh', 'barkskin', 'entangle', 'eldritch-blast', 'hold', 'shatter']) {
      expect(getAbility(id).id).toBe(id);
    }
    for (const id of ['vicas', 'azrael', 'lyra', 'thump', 'rooker']) {
      for (const level of [1, 2, 3, 4]) {
        const u = H(id, level, 0, 0);
        expect(u.abilities).toHaveLength(level >= 3 ? 3 : 2);
      }
    }
  });
});
