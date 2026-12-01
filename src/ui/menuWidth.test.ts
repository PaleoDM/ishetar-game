import { describe, expect, it } from 'vitest';
import { fitMenuWidth } from './menuWidth';

const PAD = 6;

describe('a menu fits its longest entry', () => {
  it("widens a fixed width to fit the guide's longest section title, and keeps a wider one", () => {
    const titles = ['Stats', 'Experience and Levels', 'HP, Healing and Knock-out'].map((label) => ({ label }));
    expect(fitMenuWidth(titles, 160, PAD)).toBeGreaterThan(160);
    expect(fitMenuWidth(titles, 160, PAD)).toBeGreaterThanOrEqual(8 + 'HP, Healing and Knock-out'.length * 6);
    expect(fitMenuWidth([{ label: 'Yes' }], 96, PAD)).toBe(96);
  });

  it('makes room for a right-aligned detail, and never passes the screen', () => {
    expect(fitMenuWidth([{ label: 'Cure Light Wounds', detail: '2MP' }], 64, PAD)).toBeGreaterThan(17 * 6 + 3 * 6);
    expect(fitMenuWidth([{ label: 'x'.repeat(80) }], 96, PAD)).toBe(252);
  });
});
