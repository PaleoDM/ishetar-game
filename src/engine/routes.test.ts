import { describe, expect, it } from 'vitest';
import { readRoute } from './routes';

describe('URL routes (architecture §6.5)', () => {
  it('starts at the title with no scene', () => {
    expect(readRoute('')).toMatchObject({ scene: 'title', campaign: null, slot: null });
    expect(readRoute('?campaign=slice&pad=1&dpr=2.625')).toMatchObject({ scene: 'title', campaign: 'slice' });
  });

  it('reaches the new screens by name', () => {
    expect(readRoute('?scene=title').scene).toBe('title');
    expect(readRoute('?scene=saves').scene).toBe('saves');
  });

  it('keeps every existing route exactly as it was', () => {
    expect(readRoute('?scene=field')).toMatchObject({ scene: 'field', map: null, slot: null });
    expect(readRoute('?scene=field&map=outskirts&spot=start&slot=2')).toMatchObject({ scene: 'field', map: 'outskirts', spot: 'start', slot: 2 });
    expect(readRoute('?scene=battle&encounter=ridge&seed=7')).toMatchObject({ scene: 'battle', encounter: 'ridge' });
    expect(readRoute('?scene=cutaway').scene).toBe('cutaway');
    expect(readRoute('?scene=cutscene&id=opening')).toMatchObject({ scene: 'cutscene', illustration: 'opening' });
    expect(readRoute('?scene=nonsense').scene).toBe('field');
  });

  it('still sends an old-style URL (no scene, but a map, spot, encounter, id or slot) straight to the field', () => {
    expect(readRoute('?slot=2')).toMatchObject({ scene: 'field', slot: 2 });
    expect(readRoute('?map=outskirts&spot=shrine')).toMatchObject({ scene: 'field', map: 'outskirts' });
    expect(readRoute('?slot=0').scene).toBe('title');
    expect(readRoute('?slot=abc').scene).toBe('title');
  });
});
