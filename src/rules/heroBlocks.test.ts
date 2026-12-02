// A building block the heroes needed (Q-13): a heal that revives at range.
import { afterEach, describe, expect, it } from 'vitest';
import { previewAbility, resolveAction, scriptedRng, validateAction } from './index';
import { arena, gloom, hero } from './testkit';
import { useSliceCampaign } from '../campaign/testing';
import type { Action } from './types';

afterEach(() => useSliceCampaign());

const ability = (id: string, target: { x: number; y: number }): Action => ({ type: 'ability', abilityId: id, target });

describe('a heal revives a knocked-out ally at range', () => {
  const setup = (gap: number) => {
    const healer = hero('healer', 1, 4, { abilities: ['test-heal-word'], mana: 5 });
    const down = hero('down', 1 + gap, 4, { hp: 0, knockedOut: true });
    return { s: arena([healer, down, gloom('g', 11, 8)]), healer, down };
  };

  it('Healing Word brings an ally back from 0 HP at its full range 4', () => {
    const { s, down } = setup(4);
    expect(previewAbility(s, 'healer', 'test-heal-word', { x: 5, y: 4 }).valid).toBe(true);
    const r = resolveAction(s, 'healer', ability('test-heal-word', { x: 5, y: 4 }), scriptedRng([2]));
    expect(r.ok).toBe(true);
    expect(r.targets[0]).toMatchObject({ outcome: 'heal', revived: true });
    expect(down.knockedOut).toBe(false);
    expect(down.hp).toBe(r.targets[0].healed);
    expect(down.hp).toBeGreaterThan(0);
  });

  it('is out of range one tile farther', () => {
    const { s } = setup(5);
    expect(validateAction(s, 'healer', ability('test-heal-word', { x: 6, y: 4 }))).toBe('out of range');
  });
});
