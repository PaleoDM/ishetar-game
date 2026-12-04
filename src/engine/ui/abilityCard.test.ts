/**
 * The shared ability card (playtest note 4) and its layout, on the slice's frozen test abilities: one line of prose, then a table
 * read live from the data, with Save and Conditions only when they apply, and no number said twice.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import type { AbilityDef, Campaign } from '../../campaign';
import { useTestCampaign } from '../../campaign/testing';
import { abilityCard, abilitySummary, proseOf, shapeSize } from './abilityText';
import { layoutCard, layoutTable, textW } from './layout';
import { showDice } from './words';

let c: Campaign;
beforeAll(() => {
  c = useTestCampaign('slice');
});
const rows = (a: AbilityDef, o = {}) => Object.fromEntries(abilityCard(a, c, o).rows.map((r) => [r.key, r.value]));
const labels = (a: AbilityDef) => abilityCard(a, c).rows.map((r) => r.label);

describe('the ability card', () => {
  it('reads a heal as one line of prose and a table with its dice, its range once and its cost', () => {
    const a = c.abilities['test-heal-word'];
    const m = abilityCard(a, c, { pool: 'Mana' });
    expect(m.prose).toBe(proseOf(a.description));
    expect(rows(a, { pool: 'Mana' })).toEqual({ type: 'Heal', target: 'One ally', range: '4', cost: '1 Mana', effect: 'Heals 1d4+2 HP' });
    expect(labels(a)).not.toContain('Save'); // no save, no Save row
  });

  it('shows a spell\'s save, and what a passed save leaves of its condition', () => {
    const lance = c.abilities['frost-lance'];
    expect(rows(lance)).toMatchObject({ type: 'Spell Save', effect: '1d4+4 damage', save: 'Resilience vs Magic: half damage' });
    expect(labels(lance)).not.toContain('Conditions'); // no condition, no Conditions row
    expect(rows(c.abilities['cinder-spit']).conditions).toBe('Burning 2 turns (half on a save): 2 damage a turn'); // a weak condition halves
  });

  it('labels every Type the way D-256 says: Attack, Spell Save, Heal, Buff, Debuff, Cleanse, Terrain, Special', () => {
    const type = (a: AbilityDef) => rows(a).type;
    expect(type(c.abilities.blade)).toBe('Attack');
    expect(type(c.abilities['frost-lance'])).toBe('Spell Save');
    expect(type(c.abilities['test-heal-word'])).toBe('Heal');
    expect(type(c.abilities.guard)).toBe('Buff');
    expect(type(c.abilities['test-expose'])).toBe('Debuff');
    expect(type(c.abilities['test-restoration'])).toBe('Cleanse');
    expect(type({ ...c.abilities['test-spike-growth'], roll: 'none', damage: undefined })).toBe('Terrain');
    expect(type({ ...c.abilities.blade, roll: 'none' })).toBe('Special');
  });

  it('names an area by its shape and counts its squares from the rules\' shape code', () => {
    expect(rows(c.abilities['flame-cross'])).toMatchObject({ target: 'Cross, 5 squares' });
    expect(labels(c.abilities['flame-cross'])).toContain('Area');
    expect(rows(c.abilities['test-spike-growth']).target).toBe('Square, 9 squares');
    expect(shapeSize('square', 3)).toBe(9);
  });

  it('reads new kinds of data without new text: a rolled duration, a saved duration, a condition that lasts until broken', () => {
    const spit = c.abilities['cinder-spit'];
    const rolled = { ...spit, condition: { ...spit.condition!, turns: 3, turnsDice: { fixed: 0, count: 1, sides: 4 }, savedTurns: 1 } };
    expect(rows(rolled).conditions).toBe('Burning 1d4 turns (1 on a save): 2 damage a turn');
    const hide = c.abilities['test-hide'];
    const held = { ...hide, condition: { ...hide.condition!, turns: 99, untilBroken: true } };
    expect(rows(held)).toMatchObject({ conditions: 'Hidden until broken: +2 Defense', note: 'Ends when you attack' });
    expect(Object.values(rows(held)).join(' ')).not.toContain('99');
    const dagger = { ...c.abilities['test-psychic-blade'], bonusDamage: [{ userHas: 'hidden', damage: { fixed: 0, count: 1, sides: 10 } }] };
    expect(rows(dagger).effect).toBe('1d6 damage; +1d10 while Hidden');
    // a save that shrinks the effect, not the turns, is said after the effect (D-390: "(only 1 on a save)" read as one turn)
    const expose = c.abilities['test-expose'];
    const fear = { ...expose, roll: 'save' as const, condition: { ...expose.condition!, turns: 3, turnsDice: { fixed: 0, count: 1, sides: 4 }, savedMagnitude: 1 } };
    expect(rows(fear).conditions).toBe('Exposed 1d4 turns: -2 Defense (-1 on a save)');
  });

  it("takes the description's first sentence as the prose, so the numbers it spells out aren't said twice", () => {
    expect(proseOf('Freeze the target in place with arcane force: held for 1d4 turns, or 1 on a passed save.')).toBe('Freeze the target in place with arcane force.');
    expect(proseOf('A thrown blade of pure thought. +1d10 while Hidden.')).toBe('A thrown blade of pure thought.');
    expect(proseOf('A powerful melee strike.')).toBe('A powerful melee strike.');
  });

  it('gives a list row its name, cost, range and first effect', () => {
    expect(abilitySummary(c.abilities['frost-lance'], c, { pool: 'Mana' })).toMatchObject({ cost: '3 Mana', range: '4', effect: '1d4+4 dmg' });
    expect(abilitySummary(c.abilities.guard, c)).toMatchObject({ cost: '2 MP', range: 'Self', effect: 'Guarded' });
  });

  it('writes dice the tabletop way', () => {
    expect(showDice({ fixed: 2, count: 1, sides: 4 })).toBe('1d4+2');
    expect(showDice({ fixed: 0, count: 2, sides: 6 })).toBe('2d6');
    expect(showDice({ fixed: 5, count: 0, sides: 0 })).toBe('5');
  });
});

describe('the layout', () => {
  it('pairs Type with Cost and Range with the target when both fit, and keeps every run inside the card', () => {
    const m = abilityCard(c.abilities['frost-lance'], c, { pool: 'Mana' });
    const l = layoutCard(m, 236, { title: false });
    const typeRun = l.runs.find((r) => r.text === 'Spell Save')!;
    expect(l.runs.find((r) => r.text === '3 Mana')!.y).toBe(typeRun.y); // Type | Cost on one line
    for (const r of l.runs) expect(r.x + textW(r.text)).toBeLessThanOrEqual(236);
    const narrow = layoutCard(m, 140, { title: false });
    for (const r of narrow.runs) expect(r.x + textW(r.text)).toBeLessThanOrEqual(140);
    expect(narrow.height).toBeGreaterThan(l.height);
  });

  it('right-aligns a column of numbers and wraps the last column', () => {
    const t = layoutTable(0, 0, 120, ['Moves', 'Open'], [['On foot', '1'], ['Flying', '-']]);
    const ones = t.runs.filter((r) => r.text === '1' || r.text === '-');
    expect(ones.every((r) => r.align === 'right')).toBe(true);
    const long = layoutTable(0, 0, 120, null, [['HP', 'What a hero can take before they are knocked out.']]);
    expect(long.height).toBeGreaterThan(10);
  });
});
