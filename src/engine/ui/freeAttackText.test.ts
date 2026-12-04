/**
 * The free attack's growing dice, as the player reads them (D-301): the battle's ability card (given the unit's level), the hero page at a level,
 * and the short line in a list. Below level 5 the text is exactly Chapter 1's.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import type { Campaign } from '../../campaign';
import { useTestCampaign } from '../../campaign/testing';
import { abilityCard, abilitySummary } from './abilityText';
import { heroStatus } from './heroStatus';

let c: Campaign;
beforeAll(() => {
  c = useTestCampaign('ishetar');
});
const effect = (id: string, level?: number) => abilityCard(c.abilities[id], c, { level }).rows.filter((r) => r.key === 'effect').map((r) => r.value).join(' | ');

describe('the card says the dice the unit has', () => {
  it('Eldritch Blast: 1d10 through level 4, 2d10 at 5, 3d10 at 11', () => {
    expect([1, 4, 5, 11].map((l) => effect('eldritch-blast', l))).toEqual(['1d10 damage', '1d10 damage', '2d10 damage', '3d10 damage']);
  });

  it('with no level the card shows the first step and says it grows, in the existing words', () => {
    expect(effect('eldritch-blast')).toBe('1d10 damage, more at higher levels');
    expect(effect('shatter')).not.toContain('more at higher levels'); // a costed spell never grows
    expect(effect('cure-light-wounds', 4)).not.toContain('2d'); // a heal is its own thing
  });

  it("Sprigg's Spore Shot, drawn at his fixed level 4 as the battle and his page draw it, never says it grows (D-390)", () => {
    expect(effect('spore-shot', 4)).toBe('1d6 damage');
    expect(heroStatus(c, 'sprigg').abilities.find((a) => a.id === 'spore-shot')?.effect).not.toContain('more');
  });

  it("Fear's card says its save after the effect, so it can't read as one turn (D-390)", () => {
    const conds = abilityCard(c.abilities.fear, c, { level: 5 }).rows.find((r) => r.key === 'conditions')?.value;
    expect(conds).toBe('Fear 1d4 turns: -2 Attack, -2 Defense (-1 and -1 on a save)');
  });

  it("Psychic Dagger's Hidden bonus line grows with the dagger", () => {
    expect(effect('psychic-dagger', 4)).toBe('1d6 damage; +1d10 while Hidden');
    expect(effect('psychic-dagger', 5)).toBe('2d6 damage; +2d10 while Hidden');
    expect(effect('psychic-dagger', 11)).toBe('3d6 damage; +3d10 while Hidden');
  });

  it('the one-line summary in a list too', () => {
    expect(abilitySummary(c.abilities['punch'], c, { level: 4 }).effect).toBe('1d10 dmg');
    expect(abilitySummary(c.abilities['punch'], c, { level: 5 }).effect).toBe('2d10 dmg');
  });

  it('the hero page (and so the Combat Guide) reads the dice at the level it shows', () => {
    const free = (hero: string, level: number) => heroStatus(c, hero, level).abilities[0].effect;
    expect([4, 5].map((l) => free('thump', l))).toEqual(['1d8 dmg', '2d8 dmg']);
    expect([4, 5].map((l) => free('lyra', l))).toEqual(['1d6 dmg', '2d6 dmg']);
    expect([4, 5].map((l) => free('vicas', l))).toEqual(['1d10 dmg', '2d10 dmg']);
  });
});
