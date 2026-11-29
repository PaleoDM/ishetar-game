import { describe, expect, it } from 'vitest';
import { battleParams } from './params';
import { devWinEnabled } from './devWin';

describe('battle URL flags (note 35)', () => {
  it('?debug=1 is Auto win only: it does not turn the AI trace on', () => {
    const p = battleParams('?debug=1');
    expect(p.debug).toBe(true);
    expect(p.ai).toBe(false);
    expect(devWinEnabled(p.debug, true)).toBe(true);
    expect(devWinEnabled(p.debug, false)).toBe(false); // never in a production build
  });

  it('?ai=1 is the AI trace only: it does not give Auto win', () => {
    const p = battleParams('?ai=1');
    expect(p.ai).toBe(true);
    expect(p.debug).toBe(false);
    expect(devWinEnabled(p.debug, true)).toBe(false);
  });

  it('with neither flag both are off', () => {
    expect(battleParams('?seed=7')).toMatchObject({ seed: 7, debug: false, ai: false, cutaways: true });
  });
});
