// Pixel comparison of two PNG buffers with pixelmatch.
import { PNG } from 'pngjs';
import pixelmatch from 'pixelmatch';

/**
 * Compare `actual` to `expected` (PNG buffers). tolerance: { pixelThreshold (0..1, per-pixel colour distance),
 * maxDiffRatio (fraction of pixels allowed to differ), maxDiffPixels (absolute, optional) }, mask: [[x,y,w,h]] regions ignored.
 * Returns { ok, diffPixels, ratio, sizeMismatch, diffPng }.
 */
export function compare(actual, expected, tolerance = {}, mask = []) {
  const a = PNG.sync.read(actual);
  const e = PNG.sync.read(expected);
  if (a.width !== e.width || a.height !== e.height) return { ok: false, sizeMismatch: `${a.width}x${a.height} vs baseline ${e.width}x${e.height}`, diffPixels: a.width * a.height, ratio: 1, diffPng: null };
  for (const [x, y, w, h] of mask) for (const img of [a, e]) for (let j = y; j < Math.min(img.height, y + h); j++) for (let i = x; i < Math.min(img.width, x + w); i++) { const k = (j * img.width + i) * 4; img.data[k] = img.data[k + 1] = img.data[k + 2] = 0; img.data[k + 3] = 255; }
  const diff = new PNG({ width: a.width, height: a.height });
  const diffPixels = pixelmatch(a.data, e.data, diff.data, a.width, a.height, { threshold: tolerance.pixelThreshold ?? 0.1, includeAA: false });
  const ratio = diffPixels / (a.width * a.height);
  const ok = diffPixels <= (tolerance.maxDiffPixels ?? 0) || ratio <= (tolerance.maxDiffRatio ?? 0);
  return { ok, diffPixels, ratio, sizeMismatch: null, diffPng: diffPixels ? PNG.sync.write(diff) : null };
}
