// Art R&D: tiny PNG helpers on top of pngjs (already a devDependency of the game).
import fs from 'node:fs';
import path from 'node:path';
import { PNG } from 'pngjs';
import { PAL } from './render.mjs';

export function canvas(W, H, bg = null) {
  const img = { W, H, data: new Uint8Array(W * H * 4) };
  if (bg != null) fillRect(img, 0, 0, W, H, bg);
  return img;
}
export function fillRect(img, x0, y0, w, h, rgb, a = 255) {
  for (let y = Math.max(0, y0); y < Math.min(img.H, y0 + h); y++) for (let x = Math.max(0, x0); x < Math.min(img.W, x0 + w); x++) {
    const i = (y * img.W + x) * 4;
    img.data[i] = (rgb >> 16) & 255; img.data[i + 1] = (rgb >> 8) & 255; img.data[i + 2] = rgb & 255; img.data[i + 3] = a;
  }
}
/** Palette-character grid -> RGBA image. */
export function fromChars(px, W, H) {
  const img = canvas(W, H);
  for (let k = 0; k < W * H; k++) {
    const ch = px[k]; if (ch === '.') continue;
    const c = PAL[ch]; if (c == null) throw new Error('unknown palette char ' + ch);
    img.data[k * 4] = (c >> 16) & 255; img.data[k * 4 + 1] = (c >> 8) & 255; img.data[k * 4 + 2] = c & 255; img.data[k * 4 + 3] = 255;
  }
  return img;
}
/** Nearest-neighbour blit with integer scale, alpha-tested. */
export function blit(dst, src, dx, dy, s = 1) {
  for (let y = 0; y < src.H * s; y++) for (let x = 0; x < src.W * s; x++) {
    const si = (((y / s) | 0) * src.W + ((x / s) | 0)) * 4;
    if (src.data[si + 3] < 128) continue;
    const X = dx + x, Y = dy + y; if (X < 0 || Y < 0 || X >= dst.W || Y >= dst.H) continue;
    const di = (Y * dst.W + X) * 4;
    dst.data[di] = src.data[si]; dst.data[di + 1] = src.data[si + 1]; dst.data[di + 2] = src.data[si + 2]; dst.data[di + 3] = 255;
  }
}
export function readPNG(file) {
  const p = PNG.sync.read(fs.readFileSync(file));
  return { W: p.width, H: p.height, data: new Uint8Array(p.data) };
}
export function writePNG(file, img) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const p = new PNG({ width: img.W, height: img.H });
  p.data = Buffer.from(img.data);
  fs.writeFileSync(file, PNG.sync.write(p));
}
export function scaled(img, s) { const o = canvas(img.W * s, img.H * s); blit(o, img, 0, 0, s); return o; }
