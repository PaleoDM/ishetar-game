import { describe, expect, it } from 'vitest';
import { alertRange, chooseAction, createBattle, findPath, createRng, manhattan, newHeroProgress, previewAbility, remember, resolveAction, runEnemyTurn, scriptedRng, startNextTurn, updateAwareness } from './index';
import { arena, ember, gloom, hero } from './testkit';
import type { Unit } from './types';

const seeds = Array.from({ length: 25 }, (_, i) => i + 1);

describe('enemy AI: profiles', () => {
  it('a Brute attacks an adjacent hero with Claw (never wanders off)', () => {
    for (const seed of seeds) {
      const wren = hero('wren', 5, 4);
      const g = gloom('g', 6, 4);
      const s = arena([wren, g]);
      const c = chooseAction(s, 'g', createRng(seed));
      expect(c.idle).toBe(false);
      expect(c.ability, `seed ${seed}`).toBe('claw');
      expect(c.target).toEqual({ x: 5, y: 4 });
      expect(c.action).toEqual({ type: 'ability', abilityId: 'claw', target: { x: 5, y: 4 } });
    }
  });

  it('a Brute charges: with a hero 5 tiles away it closes to melee and claws', () => {
    for (const seed of seeds) {
      const wren = hero('wren', 2, 4);
      const g = gloom('g', 7, 4);
      const s = arena([wren, g]);
      const c = chooseAction(s, 'g', createRng(seed));
      expect(c.ability).toBe('claw');
      expect(c.moveTo && manhattan(c.moveTo, wren)).toBe(1);
    }
  });

  it('a Hunter stays at max range (3) and spits instead of clawing', () => {
    for (const seed of seeds) {
      const wren = hero('wren', 2, 4);
      const e = ember('e', 8, 4);
      const s = arena([wren, e]);
      const c = chooseAction(s, 'e', createRng(seed));
      expect(c.ability, `seed ${seed}`).toBe('cinder-spit');
      expect(c.moveTo).not.toBeNull();
      expect(manhattan(c.moveTo as { x: number; y: number }, wren)).toBe(3);
    }
  });

  it('a Hunter that starts adjacent backs off to range before spitting', () => {
    const wren = hero('wren', 5, 4);
    const e = ember('e', 6, 4);
    const s = arena([wren, e]);
    const c = chooseAction(s, 'e', createRng(3));
    expect(c.ability).toBe('cinder-spit');
    expect(manhattan(c.moveTo as { x: number; y: number }, wren)).toBe(3);
  });

  it('a Hunter out of Mana falls back to Claw rather than idling', () => {
    const wren = hero('wren', 4, 4);
    const e = ember('e', 8, 4, { mana: 0 });
    const s = arena([wren, e]);
    const c = chooseAction(s, 'e', createRng(5));
    expect(c.ability).toBe('claw');
  });

  it('a Hunter likes cover: given the choice at equal range it picks rubble', () => {
    // rubble on the whole ring at range 3 from Wren except open tiles
    const wren = hero('wren', 2, 4);
    const e = ember('e', 8, 4);
    const s = arena([wren, e], 12, 9, { '5,4': 'rubble' });
    const c = chooseAction(s, 'e', createRng(1));
    expect(c.moveTo).toEqual({ x: 5, y: 4 });
  });

  it('with several heroes in reach, scoring is stable between runs of the same seed', () => {
    const mk = () => arena([hero('wren', 3, 4), hero('lyra', 3, 6), gloom('g', 6, 5)]);
    const a = chooseAction(mk(), 'g', createRng(8));
    const b = chooseAction(mk(), 'g', createRng(8));
    expect(a).toEqual(b);
  });
});

describe('enemy AI: intelligence tiers', () => {
  const twoHeroes = () => {
    const wren = hero('wren', 5, 4);
    const lyra = hero('lyra', 7, 4);
    // a skirmisher stands between them; both are adjacent
    const prowler: Unit = gloom('p', 6, 4, { profile: 'skirmisher', tier: 'cunning' });
    return { wren, lyra, prowler, s: arena([wren, lyra, prowler]) };
  };

  it('Cunning: targets the hero it saw heal', () => {
    for (const seed of seeds) {
      const { prowler, s } = twoHeroes();
      remember(prowler, 'saw-heal', 'lyra', 1);
      const c = chooseAction(s, 'p', createRng(seed));
      expect(c.target, `seed ${seed}`).toEqual({ x: 7, y: 4 });
    }
  });

  it('without the note a Cunning skirmisher splits its attention (control)', () => {
    const hit = new Set<string>();
    for (const seed of seeds) {
      const { s } = twoHeroes();
      const c = chooseAction(s, 'p', createRng(seed));
      hit.add(`${c.target?.x}`);
    }
    expect(hit.size).toBe(2);
  });

  it('Cunning: a wounded hero (visible HP) draws fire', () => {
    for (const seed of seeds) {
      const { prowler, wren, s } = twoHeroes();
      wren.hp = 4;
      expect(prowler.tier).toBe('cunning');
      const c = chooseAction(s, 'p', createRng(seed));
      expect(c.target).toEqual({ x: 5, y: 4 });
    }
  });

  it('Instinct ignores what it saw heal and cannot see HP: it favours who hit it last', () => {
    const results = new Set<number>();
    for (const seed of seeds) {
      const wren = hero('wren', 5, 4);
      const lyra = hero('lyra', 7, 4);
      const g = gloom('g', 6, 4);
      const s = arena([wren, lyra, g]);
      remember(g, 'saw-heal', 'lyra', 1);
      g.ai.lastHitBy = 'wren';
      const c = chooseAction(s, 'g', createRng(seed));
      results.add(c.target?.x ?? -1);
    }
    expect(results.has(5)).toBe(true); // goes for the one who hit it
  });

  it('Cunning learns from failed saves: a spell that failed on a target is deprioritised (my save-spell failed on X)', () => {
    // Emberling (hunter/cunning) with two heroes in spit range; it noted that Lyra passed its save twice
    const wren = hero('wren', 3, 4);
    const lyra = hero('lyra', 3, 6);
    const e = ember('e', 6, 5);
    const s = arena([wren, lyra, e]);
    remember(e, 'save-passed', 'lyra', 1);
    remember(e, 'save-passed', 'lyra', 1);
    const counts = { wren: 0, lyra: 0 };
    for (const seed of seeds) {
      const c = chooseAction(s, 'e', createRng(seed));
      if (c.ability === 'cinder-spit' && c.target) counts[c.target.y === 4 ? 'wren' : 'lyra']++;
    }
    expect(counts.wren).toBeGreaterThan(counts.lyra);
  });

  it('Tactical: sees true stats, so it finishes a nearly-dead hero it can KO', () => {
    for (const seed of seeds) {
      const wren = hero('wren', 5, 4);
      const lyra = hero('lyra', 7, 4, { hp: 2 });
      const boss = gloom('p', 6, 4, { profile: 'boss', tier: 'tactical' });
      const s = arena([wren, lyra, boss]);
      const c = chooseAction(s, 'p', createRng(seed));
      expect(c.target).toEqual({ x: 7, y: 4 });
    }
  });
});

describe('enemy AI: friendly fire', () => {
  it('a caster avoids a Flame Cross placement that burns its own ally', () => {
    const wren = hero('wren', 5, 4);
    const pet = gloom('pet', 5, 5);
    const mage = ember('m', 9, 4, { profile: 'caster', tier: 'tactical', abilities: ['flame-cross'], mana: 12, maxMana: 12 });
    const s = arena([wren, pet, mage]);
    for (const seed of seeds) {
      const c = chooseAction(s, 'm', createRng(seed));
      expect(c.ability).toBe('flame-cross');
      // evaluate from where it will stand
      const clone = arena([hero('wren', 5, 4), gloom('pet', 5, 5), ember('m', (c.moveTo ?? { x: 9, y: 4 }).x, (c.moveTo ?? { x: 9, y: 4 }).y, { abilities: ['flame-cross'], mana: 12 })]);
      const p = previewAbility(clone, 'm', 'flame-cross', c.target as { x: number; y: number });
      expect(p.valid).toBe(true);
      expect(p.unitIds).toContain('wren');
      expect(p.unitIds).not.toContain('pet');
    }
  });
});

describe('enemy AI: alert and wake rules (D-054)', () => {
  it('idle units stay idle while no hero is inside the alert range', () => {
    const s = arena([hero('wren', 0, 0), gloom('g', 11, 8, { ai: { awake: false, lastHitBy: null, memory: [], pack: 'a' } })], 16, 12);
    const c = chooseAction(s, 'g', createRng(1));
    expect(c.idle).toBe(true);
    expect(c.action).toEqual({ type: 'wait' });
    expect(c.moveTo).toBeNull();
  });

  it('alert range grows every round until the idle unit wakes', () => {
    const idleAi = () => ({ awake: false, lastHitBy: null, memory: [], pack: 'a' });
    const s = arena([hero('wren', 0, 0), gloom('g', 9, 4, { ai: idleAi() })], 16, 12);
    expect(manhattan(s.units[0], s.units[1])).toBe(13);
    expect(alertRange(s)).toBe(5);
    s.round = 3;
    expect(alertRange(s)).toBe(7);
    expect(updateAwareness(s)).toEqual([]);
    s.round = 9;
    expect(alertRange(s)).toBe(13);
    expect(updateAwareness(s)).toEqual(['g']);
    expect(chooseAction(s, 'g', createRng(1)).idle).toBe(false);
  });

  it('idle units wake when an ally is attacked (the whole pack)', () => {
    const idleAi = () => ({ awake: false, lastHitBy: null, memory: [], pack: 'a' });
    const wren = hero('wren', 0, 0);
    const near = ember('near', 4, 0, { ai: idleAi() });
    const far = gloom('far', 14, 10, { ai: idleAi() });
    const s = arena([wren, near, far], 16, 12);
    expect(far.ai.awake).toBe(false);
    const r = resolveAction(s, 'wren', { type: 'ability', abilityId: 'frost-lance', target: near }, scriptedRng([1, 1]));
    expect(r.ok).toBe(true);
    expect(near.ai.awake).toBe(true);
    expect(far.ai.awake).toBe(true);
    expect(near.ai.lastHitBy).toBe('wren');
    expect(chooseAction(s, 'far', createRng(2)).idle).toBe(false);
  });

  it('a different pack stays asleep when someone else is attacked', () => {
    const wren = hero('wren', 0, 0);
    const a = ember('a', 4, 0, { ai: { awake: false, lastHitBy: null, memory: [], pack: 'a' } });
    const b = gloom('b', 14, 10, { ai: { awake: false, lastHitBy: null, memory: [], pack: 'b' } });
    const s = arena([wren, a, b], 16, 12);
    resolveAction(s, 'wren', { type: 'ability', abilityId: 'frost-lance', target: a }, scriptedRng([1, 1]));
    expect(b.ai.awake).toBe(false);
  });

  it('an awake enemy never wastes its turn: it advances when nothing is in reach', () => {
    for (const seed of seeds) {
      const wren = hero('wren', 1, 1);
      const g = gloom('g', 14, 10);
      const s = arena([wren, g], 16, 12);
      const before = manhattan(g, wren);
      const c = chooseAction(s, 'g', createRng(seed));
      expect(c.idle).toBe(false);
      expect(c.moveTo).not.toBeNull();
      expect(manhattan(c.moveTo as { x: number; y: number }, wren)).toBeLessThan(before);
      expect(c.ability).toBeNull();
    }
  });

  it('walks around a river toward the bridge instead of pressing against the bank', () => {
    const s = createBattle('ridge', newHeroProgress('wren', 3));
    const wren = s.units[0];
    const g = s.units.find((u) => u.id === 'gloomling-1') as Unit;
    g.ai.awake = true;
    g.x = 9; // east bank, river at x=7..8 (bridge on row 6)
    g.y = 7;
    wren.x = 4;
    wren.y = 7;
    const c = chooseAction(s, 'gloomling-1', createRng(1));
    const dest = c.moveTo as { x: number; y: number };
    expect(manhattan(dest, wren)).toBe(1); // reached melee in one move
    const path = findPath(s, g, dest) ?? [];
    expect(path.some((p) => p.y === 6 && (p.x === 7 || p.x === 8))).toBe(true); // crossed on the bridge
    expect(c.ability).toBe('claw');
  });
});

describe('enemy AI: full turns', () => {
  it('runEnemyTurn moves and attacks in one call and the result is consistent', () => {
    const wren = hero('wren', 2, 4);
    const g = gloom('g', 6, 4);
    const s = arena([wren, g]);
    const t = runEnemyTurn(s, 'g', createRng(4));
    expect(t.moved).toBe(true);
    expect(manhattan(g, wren)).toBe(1);
    expect(t.result?.ok).toBe(true);
    expect(t.result?.abilityId).toBe('claw');
  });

  it('Cunning notes the outcome of its own spell (feeds later decisions)', () => {
    const wren = hero('wren', 3, 4);
    const e = ember('e', 6, 4);
    const s = arena([wren, e]);
    resolveAction(s, 'e', { type: 'ability', abilityId: 'cinder-spit', target: wren }, scriptedRng([20, 1]));
    expect(e.ai.memory.some((m) => m.kind === 'save-passed' && m.subject === 'wren')).toBe(true);
  });

  it('enemies witness heals: a hero healing is remembered by every enemy', () => {
    const wren = hero('wren', 3, 4);
    const lyra = hero('lyra', 3, 5, { hp: 5 });
    const g = gloom('g', 9, 7);
    const s = arena([wren, lyra, g]);
    s.bag.potion = 1;
    resolveAction(s, 'wren', { type: 'item', itemId: 'potion', targetId: 'lyra' }, scriptedRng([]));
    expect(g.ai.memory).toEqual([expect.objectContaining({ kind: 'saw-heal', subject: 'wren' })]);
  });

  it('simulated whole battles on the ridge always terminate with a winner', () => {
    for (let seed = 1; seed <= 12; seed++) {
      const rng = createRng(seed);
      const s = createBattle('ridge', newHeroProgress('wren', 3), { potion: 2 });
      // let the hero play by the same AI (tactical brute with its own abilities)
      const wren = s.units[0];
      wren.profile = 'hunter';
      wren.tier = 'tactical';
      let guard = 0;
      while (s.outcome === 'ongoing' && guard++ < 400) {
        const t = startNextTurn(s, rng);
        if (t.unitId === null) break;
        const u = s.units.find((v) => v.id === t.unitId) as Unit;
        // heroes are awake already; enemy awake status is handled by the AI
        runEnemyTurn(s, u.id, rng);
      }
      expect(s.outcome, `seed ${seed}`).not.toBe('ongoing');
    }
  });
});
