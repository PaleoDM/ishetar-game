import { afterEach, describe, expect, it } from 'vitest';
import { campaign } from '../campaign';
import { useSliceCampaign } from '../campaign/testing';
import { createBattle, createBattleFromUnits, newHeroProgress, reachableTiles } from './index';
import { arena, gloom, hero } from './testkit';

afterEach(() => useSliceCampaign());

describe('battle props (scenery on the map, Q-26b)', () => {
  it('a battle built from an encounter carries its props; none by default', () => {
    useSliceCampaign();
    const enc = { ...campaign().encounters.ridge, props: [{ art: 'wren', x: 4, y: 4 }] };
    expect(createBattle(enc, newHeroProgress('wren', 3)).props).toEqual([{ art: 'wren', x: 4, y: 4 }]);
    expect(createBattle('ridge', newHeroProgress('wren', 3)).props).toEqual([]);
    expect(arena([hero('wren', 1, 1)]).props).toEqual([]);
  });

  it('nobody can enter a prop tile: movement routes round it and the tile is not reachable', () => {
    const s = createBattleFromUnits({ width: 8, height: 3, units: [hero('wren', 0, 1), gloom('g', 7, 1)], props: [{ art: 'wren', x: 2, y: 1 }] });
    const wren = s.units[0];
    const tiles = reachableTiles(s, wren).map((t) => `${t.x},${t.y}`);
    expect(tiles).toContain('1,1');
    expect(tiles).not.toContain('2,1');
    expect(tiles).toContain('3,1'); // round the prop, through the row above or below
  });

  it('a prop in a one-wide corridor walls it off', () => {
    const s = createBattleFromUnits({
      width: 5,
      height: 3,
      tiles: [['rock', 'rock', 'rock', 'rock', 'rock'], ['grass', 'grass', 'grass', 'grass', 'grass'], ['rock', 'rock', 'rock', 'rock', 'rock']],
      units: [hero('wren', 0, 1)],
      props: [{ art: 'wren', x: 2, y: 1 }],
    });
    const tiles = reachableTiles(s, s.units[0]).map((t) => t.x);
    expect(Math.max(...tiles)).toBe(1);
  });
});
