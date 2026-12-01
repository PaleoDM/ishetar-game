/**
 * Escalating enemy aggression (D-212) on the five real Chapter 1 battles, with heroes who stand and wait (they only ever pass),
 * so everything that happens is the enemies' own doing. Run on content/ishetar.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { getEncounter, getMonster } from '../campaign';
import { useTestCampaign } from '../campaign/testing';
import { type BattleState, createBattle, createRng, newHeroProgress, runEnemyTurn, startNextTurn } from './index';

beforeAll(() => void useTestCampaign('ishetar'));

const BATTLES = ['south-gate', 'ogre-toll', 'oracles-shrine', 'hellhound-den', 'maple-tree'];

interface RoundLog {
  enemies: number;
  idle: string[];
  moved: number;
  acted: number;
}

/** Play `rounds` rounds with the heroes passing. Returns what the enemies did each round. */
/** The names of an encounter's back-line enemies (D-231), which may keep their square in the first rounds. */
const holdingBack = (id: string): string[] => getEncounter(id).enemies.filter((e) => e.holdBack).map((e) => getMonster(e.monster).name);

function play(id: string, seed: string, rounds: number): { s: BattleState; log: RoundLog[] } {
  const enc = getEncounter(id);
  const s = createBattle(id, (enc.party ?? []).map((p) => newHeroProgress(p.hero, p.level)));
  const rng = createRng(seed);
  const log: RoundLog[] = [];
  for (let guard = 0; guard < 2000; guard++) {
    const t = startNextTurn(s, rng);
    if (t.unitId === null || t.round > rounds) break;
    while (log.length < t.round) log.push({ enemies: 0, idle: [], moved: 0, acted: 0 });
    const u = s.units.find((v) => v.id === t.unitId)!;
    if (u.side !== 'enemy') continue;
    const r = runEnemyTurn(s, u.id, rng);
    const entry = log[t.round - 1];
    entry.enemies++;
    if (r.moved) entry.moved++;
    if (r.result?.ok) entry.acted++;
    if (!r.moved && !r.result?.ok) entry.idle.push(u.name);
  }
  return { s, log };
}

describe('every enemy acts from round 1, in all five Chapter 1 battles (D-212)', () => {
  for (const id of BATTLES) {
    it(`${id}: no idle enemy in round 1, whatever the seed`, () => {
      for (const seed of ['a', 'b', 'c', 'd']) {
        const { log } = play(id, `${id}:${seed}`, 1);
        expect(log[0].enemies, 'enemy turns in round 1').toBeGreaterThan(0);
        // the one exception is a back-line enemy holding its square (D-231: Vessan, until round 3 or a hero comes near)
        expect(log[0].idle.filter((n) => !holdingBack(id).some((h) => n.startsWith(h))), `${id} ${seed}`).toEqual([]);
      }
    });
  }

  it('the early rounds are cautious: the fight is not joined in round 1 on the four open battles', () => {
    for (const id of ['south-gate', 'ogre-toll', 'oracles-shrine', 'hellhound-den']) {
      const { log } = play(id, `${id}:cautious`, 1);
      expect(log[0].acted, id).toBe(0); // they advance and play their roles, but nobody strikes yet
      const held = log[0].idle.filter((n) => holdingBack(id).some((h) => n.startsWith(h))).length; // a back-line enemy keeps its square (D-231)
      expect(log[0].moved + held, id).toBe(log[0].enemies);
    }
  });

  it('by round 4 they commit: most enemies are using abilities on the party', () => {
    for (const id of BATTLES) {
      const { log } = play(id, `${id}:commit`, 4);
      const r = log[3];
      expect(r.acted / r.enemies, `${id} round 4`).toBeGreaterThanOrEqual(0.6);
    }
  });

  it('they grow bolder: the nearest enemy is closer to the party after each of the first three rounds', () => {
    for (const id of ['south-gate', 'ogre-toll', 'hellhound-den']) {
      const nearest: number[] = [];
      for (let rounds = 1; rounds <= 3; rounds++) {
        const { s } = play(id, `${id}:grow`, rounds);
        const heroes = s.units.filter((u) => u.side === 'hero');
        nearest.push(Math.min(...s.units.filter((u) => u.side === 'enemy').map((e) => Math.min(...heroes.map((h) => Math.abs(e.x - h.x) + Math.abs(e.y - h.y))))));
      }
      expect(nearest[1], id).toBeLessThan(nearest[0]);
      expect(nearest[2], id).toBeLessThanOrEqual(nearest[1]);
    }
  });
});
