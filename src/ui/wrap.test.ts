import { describe, expect, it } from 'vitest';
import { FONT_CELL_W } from '../art/keys';
import { wrapText } from './wrap';

/** A wrap width that fits exactly `n` characters. */
const fit = (n: number) => n * FONT_CELL_W - 1;

describe('wrapText', () => {
  it('leaves short text alone', () => {
    expect(wrapText('hello there', fit(20))).toBe('hello there');
  });
  it('breaks on spaces, greedily', () => {
    expect(wrapText('one two three four', fit(9))).toBe('one two\nthree\nfour');
    expect(wrapText('aa bb cc', fit(8))).toBe('aa bb cc');
  });
  it('keeps explicit newlines as paragraph breaks', () => {
    expect(wrapText('a b\nc d', fit(10))).toBe('a b\nc d');
    expect(wrapText('a\n\nb', fit(10))).toBe('a\n\nb');
  });
  it('hard-breaks a word longer than the line', () => {
    expect(wrapText('abcdefghij', fit(4))).toBe('abcd\nefgh\nij');
    expect(wrapText('xx abcdefgh', fit(4))).toBe('xx\nabcd\nefgh');
  });
  it('never makes a line narrower than one character', () => {
    expect(wrapText('ab', 0)).toBe('a\nb');
  });
});
