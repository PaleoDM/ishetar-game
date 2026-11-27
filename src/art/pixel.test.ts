import { describe, expect, it } from 'vitest';
import { blank, blit, img, mirrorH, outline, remap, rng, swapPalette } from './pixel';

describe('pixel toolkit', () => {
  it('parses authored rows, ignoring indentation', () => {
    const a = img(`
      ab.
      .cd
    `);
    expect([a.w, a.h]).toEqual([3, 2]);
    expect(a.get(0, 0)).toBe('a');
    expect(a.get(2, 0)).toBe('.');
    expect(a.get(2, 1)).toBe('d');
    expect(a.get(9, 9)).toBe('.'); // out of range reads as clear
  });

  it('mirrors horizontally', () => {
    const a = mirrorH(img('ab.'));
    expect([a.get(0, 0), a.get(1, 0), a.get(2, 0)]).toEqual(['.', 'b', 'a']);
  });

  it('remaps index letters without touching clear pixels', () => {
    const a = remap(img('ab.'), { a: 'x' });
    expect([a.get(0, 0), a.get(1, 0), a.get(2, 0)]).toEqual(['x', 'b', '.']);
  });

  it('blits with clear pixels left transparent', () => {
    const dst = img('zzz\nzzz');
    blit(dst, img('a.\n.b'), 1, 0);
    expect(dst.get(0, 0)).toBe('z');
    expect(dst.get(1, 0)).toBe('a');
    expect(dst.get(2, 0)).toBe('z');
    expect(dst.get(2, 1)).toBe('b');
  });

  it('outlines a shape on its clear neighbours only, growing the image by a 1px margin', () => {
    const out = outline(img('...\n.a.\n...'), 'o');
    expect([out.w, out.h]).toEqual([5, 5]);
    expect(out.get(2, 2)).toBe('a');
    expect([out.get(1, 2), out.get(3, 2), out.get(2, 1), out.get(2, 3)]).toEqual(['o', 'o', 'o', 'o']);
    expect(out.get(1, 1)).toBe('.'); // diagonals only with { diagonal: true }
    expect(outline(img('...\n.a.\n...'), 'o', { diagonal: true }).get(1, 1)).toBe('o');
  });

  it('swaps palette entries without changing the base', () => {
    const base = { a: 1, b: 2 };
    const swapped = swapPalette(base, { b: 9 });
    expect(swapped).toEqual({ a: 1, b: 9 });
    expect(base.b).toBe(2);
  });

  it('is deterministic: the same seed gives the same stream', () => {
    const a = rng(42);
    const b = rng(42);
    const c = rng(43);
    const sa = [a(), a(), a()];
    expect(sa).toEqual([b(), b(), b()]);
    expect(sa).not.toEqual([c(), c(), c()]);
    expect(sa.every((v) => v >= 0 && v < 1)).toBe(true);
  });

  it('blank images are all clear', () => {
    expect(blank(3, 2).px.every((p) => p === '.')).toBe(true);
  });
});
