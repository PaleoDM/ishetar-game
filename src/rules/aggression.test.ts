/**
 * The enemy leash (D-250, the original's AIController) on the real Chapter 1 battles, with heroes who stand and wait (they only
 * ever pass), so everything that happens is the enemies' own doing. Run on content/ishetar.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { getEncounter, tuning } from '../campaign';
import { useTestCampaign } from '../campaign/testing';
import { type BattleState, chooseAction, createBattle, createRng, newHeroProgress, runEnemyTurn, startNextTurn } from './index';

beforeAll(() => void useTestCampaign('ishetar'));

const BATTLES = ['south-gate', 'ogre-toll', 'oracles-shrine', 'hellhound-den', 'maple-tree'];

const dist = (a: { x: number; y: number }, b: { x: number; y: number }) => Math.abs(a.x - b.x) + Math.abs(a.y - b.y);

interface Turn {
  round: number;
  name: string;
  charge: boolean;
  /** The nearest hero at the start of its turn, and its leash then. */
  nearest: number;
  reach: number;
  moved: boolean;
  acted: boolean;
}

/** Play `rounds` rounds with the heroes passing. Returns every enemy turn. */
function play(id: string, seed: string, rounds: number): { s: BattleState; turns: Turn[] } {
  const enc = getEncounter(id);
  const s = createBattle(id, (enc.party ?? []).map((p) => newHeroProgress(p.hero, p.level)));
  const rng = createRng(seed);
  const turns: Turn[] = [];
  for (let guard = 0; guard < 2000; guard++) {
    const t = startNextTurn(s, rng);
    if (t.unitId === null || t.round > rounds) break;
    const u = s.units.find((v) => v.id === t.unitId)!;
    if (u.side !== 'enemy') continue;
    const heroes = s.units.filter((v) => v.side === 'hero' && !v.knockedOut);
    const nearest = Math.min(...heroes.map((h) => dist(u, h)));
    const reach = (s.leash ?? tuning().ai.leash!.base) + s.round;
    const r = runEnemyTurn(s, u.id, rng);
    turns.push({ round: t.round, name: u.name, charge: !!u.charge, nearest, reach, moved: !!r.moved, acted: !!r.result?.ok });
  }
  return { s, turns };
}

describe('the enemy leash (D-250)', () => {
  it('reads 5 + the round, as the original did', () => {
    expect(tuning().ai.leash).toEqual({ base: 5 });
  });

  for (const id of BATTLES) {
    it(`${id}: no enemy walks while every hero is beyond its leash (charging wisps excepted)`, () => {
      for (const seed of ['a', 'b', 'c']) {
        const { turns } = play(id, `${id}:${seed}`, 4);
        expect(turns.length).toBeGreaterThan(0);
        const strays = turns.filter((t) => !t.charge && t.moved && t.nearest > t.reach);
        expect(strays.map((t) => `round ${t.round} ${t.name} (${t.nearest} > ${t.reach})`), `${id} ${seed}`).toEqual([]);
      }
    });
  }

  it('the bands come on in waves: on the Hunting Paths, the far enemies are still holding when the near ones are moving', () => {
    const { turns } = play('ogre-toll', 'ogre-toll:waves', 8); // the party stands at the start all fight long
    const last = turns.filter((t) => t.round === 8);
    expect(last.some((t) => t.moved), 'someone is coming by round 8').toBe(true);
    expect(last.some((t) => !t.moved && t.nearest > t.reach), 'someone is still holding in round 8').toBe(true);
  });

  it('nobody strikes in round 1 on the four open battles', () => {
    for (const id of ['south-gate', 'ogre-toll', 'oracles-shrine', 'hellhound-den']) {
      const { turns } = play(id, `${id}:cautious`, 1);
      expect(turns.filter((t) => t.acted).map((t) => t.name), id).toEqual([]);
    }
  });

  it('outside its leash an enemy holds its square but still acts from it: a bow dummy shoots a hero in range without moving', () => {
    const s = createBattle(getEncounter('training-arena'), [newHeroProgress('vicas', 2)], {});
    const bow = s.units.find((u) => u.defId === 'training-dummy-bow')!;
    Object.assign(s.units.find((u) => u.id === 'vicas')!, { x: bow.x, y: bow.y + 3 }); // 3 squares: in bow range, beyond its leash (0 + round 1)
    s.round = 1;
    s.leash = 0;
    const choice = chooseAction(s, bow.id, createRng('leash-shoot'));
    expect(choice.moveTo).toBeNull();
    expect(choice.ability).toBe('bow-shot');
  });

  it('inside its leash it advances as the role AI says', () => {
    const s = createBattle(getEncounter('training-arena'), [newHeroProgress('vicas', 2)], {});
    const sword = s.units.find((u) => u.defId === 'training-dummy-sword')!;
    s.round = 1;
    s.leash = 0;
    expect(chooseAction(s, sword.id, createRng('leash-hold')).moveTo).toBeNull(); // 8 squares off, leash 1
    s.leash = 5;
    s.round = 3;
    expect(chooseAction(s, sword.id, createRng('leash-go')).moveTo).not.toBeNull(); // leash 8: it comes
  });

  it("the training arena's leash is 0 (the user's pick): the dummies wait until a hero is within the round number", () => {
    expect(getEncounter('training-arena').leash).toBe(0);
    const { turns } = play('training-arena', 'arena:wait', 3);
    expect(turns.filter((t) => t.moved).map((t) => t.name)).toEqual([]);
  });
});
