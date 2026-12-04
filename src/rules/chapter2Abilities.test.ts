/**
 * CHAPTER 2'S NEW ABILITIES (piece 5): the heroes' level-5 abilities (D-279, D-288 to D-300), Sprigg's three (D-358, D-359)
 * and the new monsters' four (D-370, D-373, D-374). All data in abilities.json and zones.json; these tests pin the rules.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { getAbility, getZone, setChapterSource, tuning } from '../campaign';
import { useTestCampaign } from '../campaign/testing';
import {
  applyCondition, chooseAction, createBattleFromUnits, createHeroUnit, createMonsterUnit, learnedAbilities, moveUnit, newHeroProgress, resolveAction, scriptedRng, startNextTurn,
  statShift, validateAction,
} from './index';
import { getHero } from '../campaign';
import type { ActionResult, BattleState, Unit } from './types';

beforeAll(() => void useTestCampaign('ishetar'));

const hero = (id: string, x: number, y: number, level = 5): Unit => createHeroUnit(newHeroProgress(id, level), { x, y }, { id, name: id });
const mob = (id: string, x: number, y: number, abilities: string[] = ['slam'], mana = 0): Unit => {
  const u = createMonsterUnit('lemure', { x, y }, { id, name: id });
  u.abilities = abilities;
  u.mana = u.maxMana = mana;
  u.hp = u.maxHp = 90; // tough enough that nothing here is a kill unless the test says so
  return u;
};
const arena = (units: Unit[], w = 12, h = 8): BattleState => createBattleFromUnits({ width: w, height: h, units });
const cast = (s: BattleState, actor: string, ability: string, at: { x: number; y: number } | undefined, rolls: number[]) =>
  resolveAction(s, actor, { type: 'ability', abilityId: ability, ...(at ? { target: { x: at.x, y: at.y } } : {}) }, scriptedRng(rolls));
const key = (t: { x: number; y: number }) => `${t.x},${t.y}`;

describe('the heroes learn their level-5 abilities at level 5 (D-279)', () => {
  const LEARNED = { lyra: 'spirit-guardians', rooker: 'fear', thump: 'thorn-whip', azrael: 'uncanny-dodge', vicas: 'flurry-of-blows' };
  for (const [h, a] of Object.entries(LEARNED)) {
    it(`${h} learns ${a} at 5 and not at 4`, () => {
      expect(learnedAbilities(getHero(h), 4)).not.toContain(a);
      expect(learnedAbilities(getHero(h), 5)).toContain(a);
      expect(hero(h, 0, 0, 5).abilities).toContain(a);
      expect(hero(h, 0, 0, 3).abilities).not.toContain(a);
    });
  }
});

describe('Spirit Guardians (D-288, D-289)', () => {
  const lyraAt = (x: number, y: number) => {
    const lyra = hero('lyra', x, y);
    const g = mob('g', 9, 3);
    return { lyra, g, s: arena([lyra, g]) };
  };

  it('costs 6 MP, is cast on herself, and covers the 12 squares within two steps of her', () => {
    const { lyra, s } = lyraAt(4, 3);
    expect(getAbility('spirit-guardians')).toMatchObject({ cost: 6, target: 'self' });
    const r = cast(s, 'lyra', 'spirit-guardians', undefined, [4]);
    expect(r.error).toBeNull();
    expect(lyra.mana).toBe(lyra.maxMana - 6);
    expect(s.zones).toHaveLength(1);
    const around = s.zones[0].tiles;
    expect(around).toHaveLength(12); // her own square is not one of them
    expect(around.some((t) => key(t) === key(lyra))).toBe(false);
    expect(around.every((t) => Math.abs(t.x - 4) + Math.abs(t.y - 3) <= 2)).toBe(true);
  });

  it('lasts 1d4+2 turns of hers', () => {
    for (const [die, turns] of [[1, 3], [4, 6]] as const) {
      const { s } = lyraAt(4, 3);
      cast(s, 'lyra', 'spirit-guardians', undefined, [die]);
      expect(s.zones[0].turnsLeft).toBe(turns);
    }
  });

  it('hurts an enemy that moves into it: 2d6, halved on a save, once per move', () => {
    const { s, g } = lyraAt(4, 3);
    g.x = 8;
    cast(s, 'lyra', 'spirit-guardians', undefined, [1]);
    const hp = g.hp;
    // the save (d20) fails, then 2d6 = 3 + 4
    const m = moveUnit(s, 'g', { x: 6, y: 3 }, scriptedRng([1, 3, 4]));
    expect(m.ok).toBe(true);
    expect(m.zoneHits).toHaveLength(1);
    expect(m.zoneHits[0].damage).toBe(7);
    expect(g.hp).toBe(hp - 7);
  });

  it('a passed save halves it', () => {
    const { s, g } = lyraAt(4, 3);
    g.x = 8;
    cast(s, 'lyra', 'spirit-guardians', undefined, [1]);
    const m = moveUnit(s, 'g', { x: 6, y: 3 }, scriptedRng([20, 3, 4]));
    expect(m.zoneHits[0].damage).toBe(3);
  });

  it('hurts an enemy that starts its turn inside it', () => {
    const { s, g, lyra } = lyraAt(4, 3);
    g.x = 5;
    g.y = 3;
    cast(s, 'lyra', 'spirit-guardians', undefined, [1]);
    expect(lyra.conditions).toEqual([]);
    const hp = g.hp;
    // initiative d20 per unit (the lemure first), then the save fails, then 2d6 = 5 + 5
    const t = startNextTurn(s, scriptedRng([1, 20, 1, 5, 5]));
    expect(t.events.find((e) => e.type === 'zone')).toMatchObject({ unitId: 'g', zoneId: 'spirit-guardians' });
    expect(g.hp).toBe(hp - 10);
  });

  it('never hurts allies', () => {
    const lyra = hero('lyra', 4, 3);
    const vicas = hero('vicas', 8, 3);
    const s = arena([lyra, vicas, mob('g', 10, 6)]);
    cast(s, 'lyra', 'spirit-guardians', undefined, [1]);
    const hp = vicas.hp;
    const m = moveUnit(s, 'vicas', { x: 5, y: 3 }, scriptedRng([1, 6, 6]));
    expect(m.zoneHits).toHaveLength(0);
    expect(vicas.hp).toBe(hp);
  });

  it('moves with her, and Lyra walking onto enemies does not hurt them', () => {
    const { s, g, lyra } = lyraAt(2, 3);
    g.x = 5;
    g.y = 3;
    cast(s, 'lyra', 'spirit-guardians', undefined, [1]);
    expect(s.zones[0].tiles.some((t) => key(t) === '4,3')).toBe(true);
    const hp = g.hp;
    // she steps right: the ring now reaches the lemure, which was outside it
    const m = moveUnit(s, 'lyra', { x: 3, y: 3 }, scriptedRng([1, 6, 6]));
    expect(m.ok).toBe(true);
    expect(m.zoneHits).toHaveLength(0);
    expect(g.hp).toBe(hp);
    expect(s.zones[0].tiles.some((t) => key(t) === key(g))).toBe(true);
    expect(s.zones[0].tiles.some((t) => key(t) === '0,3')).toBe(false);
    expect(lyra.x).toBe(3);
  });

  it('ends the moment she is knocked out', () => {
    const { s, lyra } = lyraAt(4, 3);
    cast(s, 'lyra', 'spirit-guardians', undefined, [1]);
    lyra.hp = 0;
    lyra.knockedOut = true;
    moveUnit(s, 'g', { x: 8, y: 3 });
    expect(s.zones).toHaveLength(0);
  });

  it('recasting restarts it instead of adding a second ring', () => {
    const { s, lyra } = lyraAt(4, 3);
    cast(s, 'lyra', 'spirit-guardians', undefined, [1]);
    lyra.mana = lyra.maxMana;
    cast(s, 'lyra', 'spirit-guardians', undefined, [4]);
    expect(s.zones).toHaveLength(1);
    expect(s.zones[0].turnsLeft).toBe(6);
  });

  it('the cast earns action XP (D-207) and is the whole ability', () => {
    expect(getZone('spirit-guardians').follows).toEqual({ radius: 2 });
    expect(getZone('spirit-guardians').affects).toBe('enemies');
    setChapterSource(() => 2); // a hero at the level cap earns no XP, so cast it as a level 4 Lyra who has it equipped
    try {
      const lyra = hero('lyra', 4, 3, 4);
      lyra.abilities.push('spirit-guardians');
      lyra.mana = lyra.maxMana = 18;
      const s = arena([lyra, mob('g', 9, 3)]);
      const r = cast(s, 'lyra', 'spirit-guardians', undefined, [1]);
      expect(r.xp.some((x) => x.unitId === 'lyra' && x.amount > 0)).toBe(true);
    } finally {
      setChapterSource(() => 1);
    }
  });
});

describe('Fear (D-294)', () => {
  it('is a 6 MP cross at range 2: a save, then -2/-2 for 1d4 turns, or -1/-1 on a pass', () => {
    expect(getAbility('fear')).toMatchObject({ cost: 6, range: 2, shape: 'cross', roll: 'save', verb: 'debuff' });
    const run = (save: number) => {
      const rooker = hero('rooker', 1, 3);
      const g = mob('g', 3, 3);
      const s = arena([rooker, g]);
      const r = cast(s, 'rooker', 'fear', g, [save, 3]);
      return { r, g, rooker };
    };
    const failed = run(1);
    expect(failed.rooker.mana).toBe(failed.rooker.maxMana - 6);
    expect(failed.g.conditions).toEqual([{ id: 'fear', turns: 3, magnitude: 2 }]);
    expect(statShift(failed.g, 'attack')).toBe(-2);
    const passed = run(20);
    expect(passed.g.conditions).toEqual([{ id: 'fear', turns: 3, magnitude: 1 }]);
    expect(statShift(passed.g, 'defense')).toBe(-1);
  });

  it('reaches everyone on the cross', () => {
    const rooker = hero('rooker', 1, 3);
    const a = mob('a', 3, 3);
    const b = mob('b', 4, 3);
    const s = arena([rooker, a, b]);
    const r = cast(s, 'rooker', 'fear', a, [1, 2, 1, 2]);
    expect(r.targets.map((t) => t.unitId).sort()).toEqual(['a', 'b']);
  });
});

describe('Thorn Whip (D-296, D-297)', () => {
  const whip = (natural: number, rolls: number[]) => {
    const thump = hero('thump', 1, 3);
    const g = mob('g', 4, 3);
    const s = arena([thump, g]);
    const r = cast(s, 'thump', 'thorn-whip', g, [natural, ...rolls]);
    return { r, g, thump };
  };

  it('costs 5 MP, range 3, an attack roll, 3d8', () => {
    expect(getAbility('thorn-whip')).toMatchObject({ cost: 5, range: 3, roll: 'attack', target: 'enemy' });
    const { r, thump } = whip(19, [5, 6, 2, 3, 6]);
    expect(thump.mana).toBe(thump.maxMana - 5);
    expect(r.targets[0].damage).toBe(13);
  });

  it('on a hit, Snared for 1d4 turns at 1d8 a turn', () => {
    const { g } = whip(19, [5, 6, 2, 3, 6]);
    expect(g.conditions).toEqual([{ id: 'snared', turns: 3, magnitude: 6 }]);
  });

  it('a miss leaves no Snare', () => {
    const { g, r } = whip(2, [5, 6, 2, 3, 6]);
    expect(r.targets[0].outcome).toBe('miss');
    expect(g.conditions).toEqual([]);
  });

  it('a Snared enemy cannot move and takes its 1d8 each turn', () => {
    const { g } = whip(19, [5, 6, 2, 3, 6]);
    const s = arena([hero('thump', 1, 3), g]);
    const hp = g.hp;
    startNextTurn(s, scriptedRng([1, 20, 1]));
    expect(g.hp).toBe(hp - 6);
    expect(moveUnit(s, 'g', { x: 5, y: 3 }).ok).toBe(false);
  });
});

describe('Uncanny Dodge (D-298)', () => {
  it('is free, on himself, and uses his action with no limit', () => {
    expect(getAbility('uncanny-dodge')).toMatchObject({ cost: 0, target: 'self', verb: 'buff' });
    const az = hero('azrael', 3, 3);
    const s = arena([az, mob('g', 8, 3)]);
    startNextTime(s);
    const r = cast(s, 'azrael', 'uncanny-dodge', undefined, []);
    expect(r.error).toBeNull();
    expect(az.conditions.map((c) => c.id)).toEqual(['uncanny-dodge']);
    expect(s.turn?.actions).toBe(1); // it is his action (Steady Hands could still give him a second, standing still)
  });

  it('can be cast every turn (nothing limits it)', () => {
    const az = hero('azrael', 3, 3);
    const s = arena([az, mob('g', 8, 3)]);
    for (let round = 0; round < 3; round++) {
      startNextTime(s);
      expect(cast(s, 'azrael', 'uncanny-dodge', undefined, []).error).toBeNull();
      startNextTurn(s, scriptedRng([1]));
    }
  });
});

/** Start the next turn with Azrael-or-Vicas-style first initiative: the first unit listed goes first. */
function startNextTime(s: BattleState): void {
  startNextTurn(s, scriptedRng([20, 1]));
}

describe('Flurry of Blows (D-299, D-300)', () => {
  const vicasAmong = (...foes: Unit[]) => {
    const vicas = hero('vicas', 3, 3);
    const s = arena([vicas, ...foes]);
    startNextTime(s);
    return { vicas, s };
  };
  const first = (s: BattleState, at: Unit, rolls: number[]) => cast(s, 'vicas', 'flurry-of-blows', at, rolls);

  it('costs 2 Ki and plays three Punches', () => {
    expect(getAbility('flurry-of-blows')).toMatchObject({ cost: 2, flurry: { ability: 'punch', blows: 3 } });
  });

  it('the first blow pays 2 Ki and uses the action; two more follow, free, with a fresh target each time', () => {
    const a = mob('a', 4, 3);
    const b = mob('b', 3, 4);
    a.hp = a.maxHp = 90;
    b.hp = b.maxHp = 90;
    const { vicas, s } = vicasAmong(a, b);
    const r1 = first(s, a, [15, 5, 4]); // hit, 2d10 = 5 + 4
    expect(r1.error).toBeNull();
    expect(vicas.mana).toBe(vicas.maxMana - 2);
    expect(r1.flurryLeft).toBe(2);
    expect(r1.targets[0].damage).toBe(9);
    // another target this time
    const r2 = first(s, b, [15, 6, 6]);
    expect(r2.error).toBeNull();
    expect(vicas.mana).toBe(vicas.maxMana - 2);
    expect(r2.flurryLeft).toBe(1);
    expect(r2.targets[0].unitId).toBe('b');
    // and the same enemy again for the last
    const r3 = first(s, b, [15, 1, 1]);
    expect(r3.flurryLeft).toBe(0);
    expect(s.turn?.flurry).toBeUndefined();
    expect(s.turn?.acted).toBe(true);
    expect(vicas.mana).toBe(vicas.maxMana - 2);
  });

  it('each blow is a normal Punch roll at his level: 2d10 at level 5', () => {
    const a = mob('a', 4, 3);
    a.hp = a.maxHp = 90;
    const { s } = vicasAmong(a);
    expect(first(s, a, [15, 7, 8]).targets[0].damage).toBe(15);
    const miss = first(s, a, [2, 7, 8]);
    expect(miss.targets[0].outcome).toBe('miss');
    expect(miss.targets[0].damage).toBe(0);
  });

  it('he cannot move or do anything else between the blows', () => {
    const a = mob('a', 4, 3);
    a.hp = a.maxHp = 90;
    const { s } = vicasAmong(a);
    first(s, a, [15, 5, 4]);
    expect(moveUnit(s, 'vicas', { x: 2, y: 3 }).ok).toBe(false);
    expect(validateAction(s, 'vicas', { type: 'ability', abilityId: 'punch', target: { x: 4, y: 3 } })).toBe('flurry-in-progress');
    expect(validateAction(s, 'vicas', { type: 'ability', abilityId: 'flurry-of-blows', target: { x: 4, y: 3 } })).toBeNull();
  });

  it('every target must be next to him', () => {
    const a = mob('a', 4, 3);
    const far = mob('far', 6, 3);
    const { s } = vicasAmong(a, far);
    expect(first(s, far, [15, 5, 4]).error).toBe('out of range');
  });

  it('a kill with nothing else next to him spends the rest of the Flurry (D-300\'s watch item)', () => {
    const a = mob('a', 4, 3);
    a.hp = 3;
    const { s } = vicasAmong(a, mob('far', 9, 6));
    const r = first(s, a, [15, 9, 9]);
    expect(r.knockedOut).toContain('a');
    expect(r.flurryLeft).toBe(0);
    expect(s.turn?.flurry).toBeUndefined();
    expect(s.turn?.acted).toBe(true);
  });

  it('the whole Flurry earns at most the action cap (D-207): the blows add up, the 2 Ki count once, a kill is on top', () => {
    setChapterSource(() => 2); // a hero at the level cap earns no XP, so throw it as a level 4 Vicas who has it equipped
    try {
      const cap = tuning().xp.action.cap;
      const works = tuning().xp.action.works;
      const ki = 2 * tuning().xp.action.perPoint;
      const flurryAt = (foe: Unit) => {
        const vicas = hero('vicas', 3, 3, 4);
        vicas.abilities.push('flurry-of-blows');
        vicas.mana = vicas.maxMana = 6;
        const s = arena([vicas, hero('azrael', 0, 7, 4), foe]);
        startNextTime(s);
        return s;
      };
      const actionXp = (r: ActionResult) => r.xp.filter((a) => a.unitId === 'vicas' && a.reason === 'action').reduce((n, a) => n + a.amount, 0);
      const a = mob('a', 4, 3);
      const s = flurryAt(a);
      // blow 1: a hit and 2 Ki; blow 2: a hit, with only the cap's last point of room; blow 3: nothing left
      const r1 = first(s, a, [15, 5, 4]);
      const r2 = first(s, a, [15, 5, 4]);
      const r3 = first(s, a, [15, 5, 4]);
      expect(actionXp(r1)).toBe(works + ki);
      expect(actionXp(r1) + actionXp(r2) + actionXp(r3)).toBe(cap);
      expect(actionXp(r3)).toBe(0);
      // a kill's bonus is on top of the cap
      const c = mob('c', 4, 3);
      c.hp = 2;
      const killing = first(flurryAt(c), c, [15, 9, 9]);
      expect(killing.xp.some((x) => x.reason === 'kill')).toBe(true);
      expect(actionXp(killing)).toBe(works + ki);
    } finally {
      setChapterSource(() => 1);
    }
  });

  it('waiting gives up the blows that are left', () => {
    const a = mob('a', 4, 3);
    a.hp = a.maxHp = 90;
    const { s } = vicasAmong(a);
    first(s, a, [15, 5, 4]);
    expect(resolveAction(s, 'vicas', { type: 'wait' }, scriptedRng([])).ok).toBe(true);
    expect(s.turn?.flurry).toBeUndefined();
  });
});

describe('Sprigg\'s abilities (D-358, D-359)', () => {
  const sprigg = (x: number, y: number, abilities: string[], mana = 9): Unit => mob('sprigg', x, y, abilities, mana);

  it('Spore Shot: free, range 2, an attack roll, 1d6; on a hit, Spored for 1 turn at 1d4, no save', () => {
    expect(getAbility('spore-shot')).toMatchObject({ cost: 0, range: 2, roll: 'attack', damage: { count: 1, sides: 6 } });
    const sp = sprigg(1, 3, ['spore-shot']);
    const g = hero('vicas', 3, 3);
    g.hp = g.maxHp = 40;
    const s = arena([sp, g]);
    const r = cast(s, 'sprigg', 'spore-shot', g, [19, 4, 3]); // hit, 1d6 = 4, spore 1d4 = 3
    expect(r.targets[0].damage).toBe(4);
    expect(g.conditions).toEqual([{ id: 'spored', turns: 1, magnitude: 3 }]);
    const miss = cast(arena([sprigg(1, 3, ['spore-shot']), hero('vicas', 3, 3)]), 'sprigg', 'spore-shot', { x: 3, y: 3 }, [2, 4, 3]);
    expect(miss.targets[0].outcome).toBe('miss');
  });

  it('the spores stack with Vicas\'s poison and tick once at the start of the next turn', () => {
    const g = hero('azrael', 3, 3);
    g.hp = g.maxHp = 40;
    applyCondition(g, 'poisoned', 2, false, 2);
    const s = arena([g, sprigg(1, 3, ['spore-shot'])]);
    cast(s, 'sprigg', 'spore-shot', g, [19, 4, 3]);
    expect(g.conditions.map((c) => c.id)).toEqual(['poisoned', 'spored']);
    const hp = g.hp;
    startNextTurn(s, scriptedRng([20, 1]));
    expect(g.hp).toBe(hp - 5);
    startNextTurn(s, scriptedRng([1]));
    expect(g.conditions.map((c) => c.id)).toEqual(['poisoned']);
  });

  it('Stun Spore is Hold under another name: 4 MP, range 2, a save, Held 1d4 turns or 1 on a pass', () => {
    const hold = getAbility('hold');
    const stun = getAbility('stun-spore');
    const strip = (a: typeof hold) => ({ ...a, id: '', name: '', description: '' });
    expect(strip(stun)).toEqual(strip(hold));
    const sp = sprigg(1, 3, ['stun-spore']);
    const g = hero('vicas', 3, 3);
    const s = arena([sp, g]);
    cast(s, 'sprigg', 'stun-spore', g, [1, 3]);
    expect(g.conditions).toEqual([{ id: 'held', turns: 3, magnitude: 0 }]);
  });

  it('Regrowth: 3 MP, an ally within 2, Mending 1d6+3 a turn for 1d4+1 turns', () => {
    expect(getAbility('regrowth')).toMatchObject({ cost: 3, range: 2, target: 'ally' });
    const sp = sprigg(1, 3, ['regrowth']);
    const ally = mob('ally', 3, 3); // Sprigg's side in this arena
    ally.hp = 10;
    const s = arena([sp, ally, hero('vicas', 9, 6)]);
    const r = cast(s, 'sprigg', 'regrowth', ally, [3, 4]); // turns 1d4+1 = 4, then heal 1d6+3 = 7
    expect(r.error).toBeNull();
    expect(sp.mana).toBe(6);
    expect(ally.conditions).toEqual([{ id: 'mending', turns: 4, magnitude: 7 }]);
    startNextTurn(s, scriptedRng([1, 20, 1])); // the ally's turn comes round: it heals
    expect(ally.hp).toBe(17);
  });
});

describe('the new monsters\' abilities (D-370, D-373, D-374)', () => {
  it('Paralyzing Tongue: 3 Mana, melee, an attack roll, 1d6; a hit Holds for 1 turn with no save', () => {
    expect(getAbility('paralyzing-tongue')).toMatchObject({ cost: 3, range: 1, roll: 'attack', damage: { count: 1, sides: 6 } });
    const ghoul = mob('ghoul', 3, 3, ['paralyzing-tongue'], 3);
    const h = hero('vicas', 4, 3);
    h.hp = h.maxHp = 40;
    const s = arena([ghoul, h]);
    const r = cast(s, 'ghoul', 'paralyzing-tongue', h, [19, 3]);
    expect(ghoul.mana).toBe(0);
    expect(r.targets[0].damage).toBe(3);
    expect(h.conditions).toEqual([{ id: 'held', turns: 1, magnitude: 0 }]);
    const missed = hero('vicas', 4, 3);
    const m = cast(arena([mob('ghoul', 3, 3, ['paralyzing-tongue'], 3), missed]), 'ghoul', 'paralyzing-tongue', missed, [2, 3]);
    expect(m.targets[0].outcome).toBe('miss');
    expect(missed.conditions).toEqual([]);
  });

  it('Flame Sphere is Fire Breath under another name', () => {
    // the same rules; its own name, words and effect (the art agent drew Flame Sphere its own)
    const strip = (a: ReturnType<typeof getAbility>) => ({ ...a, id: '', name: '', description: '', fx: '' });
    expect(strip(getAbility('flame-sphere'))).toEqual(strip(getAbility('fire-breath')));
    expect(getAbility('flame-sphere')).toMatchObject({ cost: 6, range: 2, shape: 'cross', roll: 'save', damage: { count: 4, sides: 4 } });
  });

  it('Rekindle: 3 Mana, himself only, Mending 1d6+3 for 1d4+1 turns', () => {
    expect(getAbility('rekindle')).toMatchObject({ cost: 3, target: 'self' });
    const lt = mob('lt', 3, 3, ['rekindle'], 9);
    lt.hp = 10;
    const s = arena([lt, hero('vicas', 9, 6)]);
    cast(s, 'lt', 'rekindle', undefined, [2, 6]); // 1d4+1 = 3 turns, 1d6+3 = 9
    expect(lt.mana).toBe(6);
    expect(lt.conditions).toEqual([{ id: 'mending', turns: 3, magnitude: 9 }]);
  });

  it('Shield Ally: 3 Mana, range 2, an ally, Shielded +2 DEF for 1d4+2 turns', () => {
    expect(getAbility('shield-ally')).toMatchObject({ cost: 3, range: 2, target: 'ally' });
    const sb = mob('sb', 3, 3, ['shield-ally'], 6);
    const ally = mob('ally', 5, 3);
    const s = arena([sb, ally, hero('vicas', 9, 6)]);
    cast(s, 'sb', 'shield-ally', ally, [2]);
    expect(sb.mana).toBe(3);
    expect(ally.conditions).toEqual([{ id: 'shielded', turns: 4, magnitude: 2 }]);
    expect(statShift(ally, 'defense')).toBe(2);
  });
});

describe('the AI uses the new abilities sensibly', () => {
  const choose = (s: BattleState, id: string) => {
    startNextTurn(s, scriptedRng([20, 1, 1, 1]));
    return chooseAction(s, id, scriptedRng([10, 10, 10, 10]));
  };

  it('Rekindle when hurt, not at full HP', () => {
    const hurt = mob('lt', 3, 3, ['slam', 'rekindle'], 9);
    hurt.hp = Math.floor(hurt.maxHp / 3);
    const foe = hero('vicas', 11, 6);
    const pick = choose(arena([hurt, foe]), 'lt');
    expect(pick.ability).toBe('rekindle');

    const well = mob('lt2', 3, 3, ['slam', 'rekindle'], 9);
    const pick2 = choose(arena([well, hero('vicas', 11, 6)]), 'lt2');
    expect(pick2.ability).not.toBe('rekindle');
  });

  it('Shield Ally on a threatened ally, worth much less when nobody can reach the allies', () => {
    const sb = mob('sb', 3, 3, ['slam', 'shield-ally'], 6);
    sb.profile = 'guard'; // the Shieldbearer's profile (D-374)
    sb.tier = 'cunning';
    const front = mob('front', 5, 3);
    const s = arena([sb, front, hero('vicas', 7, 3)]);
    const pick = choose(s, 'sb');
    expect(pick.ability).toBe('shield-ally');
    expect([key(sb), key(front)]).toContain(key(pick.target as { x: number; y: number })); // an ally a hero can reach: itself or the one in front

    const safe = mob('sb2', 1, 0, ['slam', 'shield-ally'], 6);
    safe.profile = 'guard';
    safe.tier = 'cunning';
    const back = mob('back', 2, 0);
    const pick2 = choose(arena([safe, back, hero('vicas', 11, 7)], 12, 8), 'sb2');
    expect(pick2.score).toBeLessThan(pick.score / 2);
  });

  it('the Tongue and Fear are worth casting at a hero in reach', () => {
    const ghoul = mob('ghoul', 3, 3, ['paralyzing-tongue'], 3);
    const pick = choose(arena([ghoul, hero('vicas', 4, 3)]), 'ghoul');
    expect(pick.ability).toBe('paralyzing-tongue');
    const caster = mob('caster', 3, 3, ['slam', 'fear'], 6);
    const pick2 = choose(arena([caster, hero('vicas', 4, 3)]), 'caster');
    expect(pick2.ability).toBe('fear');
  });
});
