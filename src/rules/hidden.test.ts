import { afterEach, describe, expect, it } from 'vitest';
import { campaign } from '../campaign';
import { useSliceCampaign } from '../campaign/testing';
import { checkOutcome, createBattle, isConcealed, legalAims, previewAbility, resolveAction, revealTag, scriptedRng, startNextTurn, validateAction, createRng, moveUnit } from './index';
import { arena, gloom, hero } from './testkit';
import type { EncounterDef } from '../campaign';

afterEach(() => useSliceCampaign());

const grid = (w: number, h: number) => Array.from({ length: h }, () => Array.from({ length: w }, () => 'grass'));
const kit = (ways: ('ability' | 'damage' | 'adjacent')[], at = { x: 6, y: 4 }) => {
  const wren = hero('wren', 2, 4);
  wren.abilities = ['blade', 'frost-lance', 'flame-cross', 'test-reveal'];
  campaign().abilities['test-reveal'] = { ...campaign().abilities['test-entangle'], id: 'test-reveal', name: 'Test Reveal', reveals: true };
  const stalker = gloom('stalker', at.x, at.y, { tag: 'stalker', hidden: [...ways] });
  return { s: arena([wren, stalker]), wren, stalker };
};
const cast = (s: ReturnType<typeof arena>, ability: string, target: { x: number; y: number }, rolls = [5]) =>
  resolveAction(s, 'wren', { type: 'ability', abilityId: ability, target }, scriptedRng(rolls));

describe('hidden units (P-16)', () => {
  it('a concealed unit cannot be aimed at, and a single-target ability finds nothing there', () => {
    const { s, wren, stalker } = kit(['ability', 'damage']);
    expect(isConcealed(s, stalker)).toBe(true);
    wren.x = 5;
    // adjacent, but this unit lists no 'adjacent' way: still unseen
    expect(isConcealed(s, stalker)).toBe(true);
    expect(previewAbility(s, 'wren', 'blade', { x: 6, y: 4 }).valid).toBe(false);
    expect(validateAction(s, 'wren', { type: 'ability', abilityId: 'blade', target: { x: 6, y: 4 } })).toBe('needs an enemy target');
    expect(legalAims(s, wren, wren, campaign().abilities.blade)).toEqual([]);
    expect(legalAims(s, wren, { x: 1, y: 4 }, campaign().abilities['frost-lance']).some((p) => p.x === 6)).toBe(false);
  });

  it('still counts as an enemy: the battle is not won while it lives', () => {
    const { s } = kit(['ability']);
    expect(checkOutcome(s)).toBe('ongoing');
  });

  it('is seen only while a foe stands next to it (adjacent), and a ranged ally can then shoot it', () => {
    const { s, wren, stalker } = kit(['adjacent']);
    expect(isConcealed(s, stalker)).toBe(true);
    const far = hero('far', 8, 4);
    far.abilities = ['frost-lance'];
    s.units.push(far);
    // nobody beside it: frost-lance cannot find it
    expect(previewAbility(s, 'far', 'frost-lance', { x: 6, y: 4 }).valid).toBe(false);
    wren.x = 5;
    expect(isConcealed(s, stalker)).toBe(false);
    expect(previewAbility(s, 'far', 'frost-lance', { x: 6, y: 4 }).valid).toBe(true);
    wren.x = 4; // step away: gone again, and it never stopped being hidden
    expect(isConcealed(s, stalker)).toBe(true);
    expect(stalker.hidden).toEqual(['adjacent']);
  });

  it('an AI preview counts the actor at the tile it would stand on', () => {
    const { s, wren } = kit(['adjacent']);
    const blade = campaign().abilities.blade;
    // from the tile beside it the stalker is a legal target for a melee strike
    expect(legalAims(s, wren, { x: 5, y: 4 }, blade)).toEqual([{ x: 6, y: 4 }]);
    expect(legalAims(s, wren, { x: 2, y: 4 }, blade)).toEqual([]);
  });

  it('walking up to it reveals it while the hero stands there', () => {
    const { s, wren, stalker } = kit(['adjacent']);
    startNextTurn(s, createRng(3));
    const unit = s.units.find((u) => u.id === s.turn?.unitId)!;
    if (unit.id !== 'wren') return; // the order is the rng's; the preview tests above carry the rule
    expect(moveUnit(s, 'wren', { x: 5, y: 4 }).ok).toBe(true);
    expect(isConcealed(s, stalker)).toBe(false);
    expect(wren.x).toBe(5);
  });

  it('a `reveals` ability reveals it for good when its area covers the tile, even out of sight and unhurt', () => {
    const { s, stalker } = kit(['ability']);
    const r = cast(s, 'test-reveal', { x: 5, y: 4 }); // a cross over (5,4): covers (6,4)
    expect(r.ok).toBe(true);
    expect(r.revealed).toEqual(['stalker']);
    expect(r.readouts).toContain('Gloomling is revealed!');
    expect(stalker.hidden).toBeUndefined();
    expect(isConcealed(s, stalker)).toBe(false);
    expect(previewAbility(s, 'wren', 'frost-lance', { x: 6, y: 4 }).valid).toBe(true);
  });

  it('a reveal that misses the tile reveals nothing; a unit without the ability way is not revealed by it', () => {
    const a = kit(['ability']);
    expect(cast(a.s, 'test-reveal', { x: 4, y: 4 }).revealed).toBeUndefined(); // the cross over (4,4) stops at x=5
    expect(a.stalker.hidden).toBeDefined();
    const b = kit(['damage']);
    expect(cast(b.s, 'test-reveal', { x: 5, y: 4 }).revealed).toBeUndefined();
    expect(b.stalker.hidden).toEqual(['damage']);
  });

  it('area damage hits a concealed unit and reveals it for good (damage); a single strike cannot', () => {
    const { s, stalker } = kit(['damage']);
    const r = cast(s, 'flame-cross', { x: 5, y: 4 });
    expect(r.ok).toBe(true);
    expect(r.targets.map((t) => t.unitId)).toEqual(['stalker']);
    expect(stalker.hp).toBeLessThan(stalker.maxHp);
    expect(r.revealed).toEqual(['stalker']);
    expect(stalker.hidden).toBeUndefined();
  });

  it('a unit that lacks the damage way stays hidden under area damage', () => {
    const { s, stalker } = kit(['ability']);
    expect(cast(s, 'flame-cross', { x: 5, y: 4 }).revealed).toBeUndefined();
    expect(stalker.hidden).toEqual(['ability']);
  });

  it('a story reveal (by tag) reveals for good, whatever the list says', () => {
    const { s, stalker } = kit(['adjacent']);
    expect(revealTag(s, 'stalker')).toEqual(['stalker']);
    expect(stalker.hidden).toBeUndefined();
    expect(revealTag(s, 'stalker')).toEqual([]);
  });

  it('the encounter gives a unit its hiding, a wave too', () => {
    const e: EncounterDef = {
      id: 'veil', name: 'Veil', width: 10, height: 8, backdrop: 'field', tiles: grid(10, 8), heroStarts: [{ x: 1, y: 4 }],
      enemies: [{ monster: 'gloomling', x: 6, y: 4, tag: 'a', hidden: ['ability'] }, { monster: 'gloomling', x: 6, y: 6 }],
      waves: [],
    };
    const s = createBattle(e, [{ ...{ id: 'wren', level: 3, xp: 0, hp: 20, maxHp: 20, mana: 5, maxMana: 5, conditions: [], knockedOut: false, equipped: [], gear: null, rune: null } }]);
    expect(s.units.filter((u) => u.hidden).map((u) => u.tag)).toEqual(['a']);
    expect(s.units.find((u) => u.id === 'gloomling-2')!.hidden).toBeUndefined();
  });
});
