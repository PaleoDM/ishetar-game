import { describe, expect, it } from 'vitest';
import { campaign, type EncounterDef } from '../../campaign';
import { useSliceCampaign } from '../../campaign/testing';
import { checkOutcome, createBattle, newHeroProgress } from '../../rules';
import { devWinEnabled, forceVictory } from './devWin';

useSliceCampaign();

const grid = (w: number, h: number) => Array.from({ length: h }, () => Array.from({ length: w }, () => 'grass'));
const encounter = (): EncounterDef => ({
  id: 'devwin',
  name: 'Dev win',
  width: 10,
  height: 8,
  backdrop: 'field',
  tiles: grid(10, 8),
  heroStarts: [{ x: 1, y: 4 }],
  enemies: [{ monster: 'gloomling', x: 6, y: 4 }],
  waves: [{ id: 'w1', trigger: { type: 'cleared' }, enemies: [{ monster: 'gloomling', x: 7, y: 3 }, { monster: 'gloomling', x: 7, y: 5 }] }],
});

describe('the dev-mode Auto win (Q-32)', () => {
  it('is on only in a dev build with the debug flag, never in the player\'s game', () => {
    expect(devWinEnabled(true, true)).toBe(true);
    expect(devWinEnabled(false, true)).toBe(false); // dev server, no flag
    expect(devWinEnabled(true, false)).toBe(false); // production build, flag in the URL
    expect(devWinEnabled(false, false)).toBe(false);
  });

  it('ends the battle as a victory through the normal outcome, waves included, and leaves the heroes standing', () => {
    expect(campaign().monsters.gloomling).toBeDefined();
    const s = createBattle(encounter(), newHeroProgress('wren', 3));
    expect(checkOutcome(s)).toBe('ongoing');
    const downed = forceVictory(s);
    expect(downed.length).toBe(3); // the first foe and both of the wave
    expect(s.outcome).toBe('victory');
    expect(s.units.filter((u) => u.side === 'enemy').every((u) => u.knockedOut)).toBe(true);
    expect(s.units.filter((u) => u.side === 'hero').every((u) => !u.knockedOut)).toBe(true);
    expect(forceVictory(s)).toEqual([]); // already decided: nothing more happens
  });
});
