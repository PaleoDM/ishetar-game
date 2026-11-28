import Phaser from 'phaser';

/**
 * Tiny pixel-art toolkit. Sprites are authored as rows of palette-index characters and kept as
 * index grids (Img). Colour only happens at the very end (Canvas.put with a Palette), so a
 * palette swap is literally "same Img, different Palette".
 *
 * '.' (and ' ') is always transparent.
 */

export type Palette = Readonly<Record<string, number>>;
export const CLEAR = '.';

export class Img {
  readonly px: string[];
  constructor(
    readonly w: number,
    readonly h: number,
    px?: string[],
  ) {
    this.px = px ?? new Array<string>(w * h).fill(CLEAR);
  }

  get(x: number, y: number): string {
    if (x < 0 || y < 0 || x >= this.w || y >= this.h) return CLEAR;
    return this.px[y * this.w + x];
  }

  set(x: number, y: number, c: string): void {
    if (x < 0 || y < 0 || x >= this.w || y >= this.h) return;
    this.px[y * this.w + x] = c;
  }

  filled(x: number, y: number): boolean {
    return this.get(x, y) !== CLEAR;
  }

  clone(): Img {
    return new Img(this.w, this.h, [...this.px]);
  }
}

/** Parse authored rows. Accepts an array of rows or one multi-line string (indentation ignored). */
export function img(src: string | readonly string[]): Img {
  const rows = (typeof src === 'string' ? src.split('\n') : [...src]).map((r) => r.trim()).filter((r) => r.length > 0);
  const w = Math.max(...rows.map((r) => r.length));
  const px: string[] = [];
  for (const r of rows) for (let x = 0; x < w; x++) px.push(x < r.length && r[x] !== ' ' ? r[x] : CLEAR);
  return new Img(w, rows.length, px);
}

export function blank(w: number, h: number): Img {
  return new Img(w, h);
}

export function mirrorH(src: Img): Img {
  const out = blank(src.w, src.h);
  for (let y = 0; y < src.h; y++) for (let x = 0; x < src.w; x++) out.set(src.w - 1 - x, y, src.get(x, y));
  return out;
}

export function mirrorV(src: Img): Img {
  const out = blank(src.w, src.h);
  for (let y = 0; y < src.h; y++) for (let x = 0; x < src.w; x++) out.set(x, src.h - 1 - y, src.get(x, y));
  return out;
}

/** Rotate 90 degrees clockwise (lossless for pixel art). */
export function rot90(src: Img): Img {
  const out = blank(src.h, src.w);
  for (let y = 0; y < src.h; y++) for (let x = 0; x < src.w; x++) out.set(src.h - 1 - y, x, src.get(x, y));
  return out;
}

/** Remap index characters (e.g. recolour one material to another inside the same palette). */
export function remap(src: Img, map: Readonly<Record<string, string>>): Img {
  return new Img(src.w, src.h, src.px.map((c) => map[c] ?? c));
}

/** Palette swap: same indices, new colours. Missing keys fall back to the base palette. */
export function swapPalette(base: Palette, overrides: Palette): Palette {
  return { ...base, ...overrides };
}

export interface BlitOpts {
  flipX?: boolean;
  /** Only draw over pixels that are already filled (for detail overlays). */
  onlyOver?: boolean;
}

/** Draw src onto dst at (x, y); transparent source pixels are skipped. */
export function blit(dst: Img, src: Img, x: number, y: number, opts: BlitOpts = {}): Img {
  for (let sy = 0; sy < src.h; sy++) {
    for (let sx = 0; sx < src.w; sx++) {
      const c = src.get(opts.flipX ? src.w - 1 - sx : sx, sy);
      if (c === CLEAR) continue;
      if (opts.onlyOver && !dst.filled(x + sx, y + sy)) continue;
      dst.set(x + sx, y + sy, c);
    }
  }
  return dst;
}

/** Copy a rectangle out of an image. */
export function crop(src: Img, x: number, y: number, w: number, h: number): Img {
  const out = blank(w, h);
  for (let yy = 0; yy < h; yy++) for (let xx = 0; xx < w; xx++) out.set(xx, yy, src.get(x + xx, y + yy));
  return out;
}

/** Put an image on a transparent w x h canvas with its top-left corner at (dx, dy): how the old-size placeholder frames are padded into the Shining Force II frames (D-097). */
export function place(src: Img, w: number, h: number, dx: number, dy: number): Img {
  return blit(blank(w, h), src, dx, dy);
}

/** Nearest-neighbour resample to w x h (any ratio). A tile stays seamless; used to bring 16 px tiles and objects to 24 px. */
export function resample(src: Img, w: number, h: number): Img {
  const out = blank(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) out.set(x, y, src.get(Math.floor((x * src.w) / w), Math.floor((y * src.h) / h)));
  return out;
}

/** Cyclic shift (keeps a tile seamless). */
export function wrapShift(src: Img, dx: number, dy: number): Img {
  const out = blank(src.w, src.h);
  for (let y = 0; y < src.h; y++)
    for (let x = 0; x < src.w; x++) out.set((((x + dx) % src.w) + src.w) % src.w, (((y + dy) % src.h) + src.h) % src.h, src.get(x, y));
  return out;
}

/** Shift each row horizontally by dx(y): a cheap lean for torsos and capes. */
export function shear(src: Img, dx: (y: number) => number): Img {
  const pad = 8;
  const out = blank(src.w + pad * 2, src.h);
  for (let y = 0; y < src.h; y++) for (let x = 0; x < src.w; x++) out.set(x + pad + Math.round(dx(y)), y, src.get(x, y));
  return crop(out, pad, 0, src.w, src.h);
}

/**
 * Add a 1px outline around the silhouette. The outline colour comes from the neighbouring
 * material (map: material char -> outline char), so a teal cloak gets a dark teal edge and skin
 * gets a dark warm edge: coloured outlines, never pure black.
 * The returned image is 2px larger (1px margin each side).
 */
export function outline(src: Img, map: Readonly<Record<string, string>> | string, opts: { diagonal?: boolean } = {}): Img {
  const out = blank(src.w + 2, src.h + 2);
  blit(out, src, 1, 1);
  const pick = (c: string) => (typeof map === 'string' ? map : (map[c] ?? map['*'] ?? 'K'));
  const n4 = [
    [0, -1],
    [-1, 0],
    [1, 0],
    [0, 1],
  ];
  const n8 = [...n4, [-1, -1], [1, -1], [-1, 1], [1, 1]];
  const ns = opts.diagonal ? n8 : n4;
  for (let y = 0; y < out.h; y++) {
    for (let x = 0; x < out.w; x++) {
      if (out.filled(x, y)) continue;
      for (const [dx, dy] of ns) {
        const c = src.get(x - 1 + dx, y - 1 + dy);
        if (c !== CLEAR) {
          out.set(x, y, pick(c));
          break;
        }
      }
    }
  }
  return out;
}

/** Replace pixels of `inside` chars that touch transparency with `edge` (inner outline). */
export function innerEdge(src: Img, edge: string, onlyChars?: string): Img {
  const out = src.clone();
  for (let y = 0; y < src.h; y++) {
    for (let x = 0; x < src.w; x++) {
      const c = src.get(x, y);
      if (c === CLEAR || (onlyChars && !onlyChars.includes(c))) continue;
      if (!src.filled(x - 1, y) || !src.filled(x + 1, y) || !src.filled(x, y - 1) || !src.filled(x, y + 1)) out.set(x, y, edge);
    }
  }
  return out;
}

/** Deterministic pseudo random (so art is identical every boot). */
export function rng(seed: number): () => number {
  let s = seed >>> 0 || 1;
  return () => {
    s ^= s << 13;
    s ^= s >>> 17;
    s ^= s << 5;
    return ((s >>> 0) % 100000) / 100000;
  };
}

/** Ordered-dither threshold (4x4 Bayer), 0..1. Used for banded SNES-style transitions. */
const BAYER4 = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
export function bayer(x: number, y: number): number {
  return (BAYER4[(y & 3) * 4 + (x & 3)] + 0.5) / 16;
}

/** An RGBA pixel buffer we paint Img data into, then hand to Phaser as a canvas texture. */
export class Canvas {
  readonly canvas: HTMLCanvasElement;
  private ctx: CanvasRenderingContext2D;
  private data: ImageData;

  constructor(
    readonly w: number,
    readonly h: number,
  ) {
    this.canvas = document.createElement('canvas');
    this.canvas.width = w;
    this.canvas.height = h;
    const ctx = this.canvas.getContext('2d', { willReadFrequently: true });
    if (!ctx) throw new Error('2d canvas unavailable');
    this.ctx = ctx;
    this.data = ctx.createImageData(w, h);
  }

  pixel(x: number, y: number, color: number): void {
    if (x < 0 || y < 0 || x >= this.w || y >= this.h) return;
    const i = (y * this.w + x) * 4;
    const d = this.data.data;
    d[i] = (color >> 16) & 255;
    d[i + 1] = (color >> 8) & 255;
    d[i + 2] = color & 255;
    d[i + 3] = 255;
  }

  rect(x: number, y: number, w: number, h: number, color: number): void {
    for (let yy = y; yy < y + h; yy++) for (let xx = x; xx < x + w; xx++) this.pixel(xx, yy, color);
  }

  /** Paint an index grid with a palette. Unknown index characters throw (catches typos). */
  put(src: Img, pal: Palette, dx: number, dy: number, name = 'sprite'): void {
    for (let y = 0; y < src.h; y++) {
      for (let x = 0; x < src.w; x++) {
        const c = src.get(x, y);
        if (c === CLEAR) continue;
        const col = pal[c];
        if (col === undefined) throw new Error(`[art] ${name}: palette has no colour for '${c}'`);
        this.pixel(dx + x, dy + y, col);
      }
    }
  }

  commit(): HTMLCanvasElement {
    this.ctx.putImageData(this.data, 0, 0);
    return this.canvas;
  }
}

/**
 * Register a canvas as a texture with numbered frames laid out left-to-right, top-to-bottom,
 * so scene.add.sprite(x, y, key, i) works. Frame 0 is the first cell.
 */
export function addSheet(scene: Phaser.Scene, key: string, c: Canvas, fw: number, fh: number, count = 1): void {
  if (scene.textures.exists(key)) scene.textures.remove(key);
  const tex = scene.textures.addCanvas(key, c.commit());
  if (!tex) throw new Error(`[art] could not create texture ${key}`);
  const cols = Math.max(1, Math.floor(c.w / fw));
  for (let i = 0; i < count; i++) tex.add(i, 0, (i % cols) * fw, Math.floor(i / cols) * fh, fw, fh);
}

/** Build a horizontal spritesheet from frames sharing one palette. */
export function sheetFromFrames(scene: Phaser.Scene, key: string, frames: Img[], pal: Palette, fw: number, fh: number): void {
  const c = new Canvas(fw * frames.length, fh);
  frames.forEach((f, i) => c.put(f, pal, i * fw, 0, `${key}#${i}`));
  addSheet(scene, key, c, fw, fh, frames.length);
}

/** Place an Img into a fixed-size frame with its pivot at (px, py) in frame space. */
export function frameOf(w: number, h: number, layers: readonly Layer[]): Img {
  const out = blank(w, h);
  for (const l of layers) {
    if (!l) continue;
    const ax = l.flipX ? l.part.img.w - 1 - l.part.ax : l.part.ax;
    blit(out, l.part.img, l.x - ax, l.y - l.part.ay, { flipX: l.flipX });
  }
  return out;
}

/** A sprite part with an anchor (joint) point. */
export interface Part {
  img: Img;
  ax: number;
  ay: number;
}
export type Layer = { part: Part; x: number; y: number; flipX?: boolean } | null | undefined | false;

export function part(src: Img, ax: number, ay: number): Part {
  return { img: src, ax, ay };
}

/** Outline a part, keeping its anchor on the same pixel. */
export function outlinedPart(src: Img, ax: number, ay: number, map: Readonly<Record<string, string>> | string): Part {
  return { img: outline(src, map), ax: ax + 1, ay: ay + 1 };
}

export interface Ellipse {
  cx: number;
  cy: number;
  rx: number;
  ry: number;
}

/**
 * Fill a union of ellipses and shade it as a rounded form lit from the top-left, using crisp
 * bands from `ramp` (dark -> light). No gradients, no dithering: flat 16-bit style bands.
 */
export function shadedBlob(
  w: number,
  h: number,
  shapes: readonly Ellipse[],
  ramp: string,
  thresholds: readonly number[] = [0.0, 0.42, 0.8],
  light: readonly [number, number, number] = [-0.5, -0.62, 0.6],
): Img {
  const out = blank(w, h);
  const len = Math.hypot(light[0], light[1], light[2]);
  const L = [light[0] / len, light[1] / len, light[2] / len];
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      let best = -1;
      let n = [0, 0, 0];
      for (const e of shapes) {
        const dx = (x + 0.5 - e.cx) / e.rx;
        const dy = (y + 0.5 - e.cy) / e.ry;
        const d2 = dx * dx + dy * dy;
        if (d2 > 1) continue;
        const nz = Math.sqrt(1 - d2);
        if (nz > best) {
          best = nz;
          n = [dx, dy, nz];
        }
      }
      if (best < 0) continue;
      const i = n[0] * L[0] + n[1] * L[1] + n[2] * L[2];
      let idx = 0;
      for (let t = 0; t < thresholds.length; t++) if (i > thresholds[t]) idx = t + 1;
      out.set(x, y, ramp[Math.min(ramp.length - 1, idx)]);
    }
  }
  return out;
}

/** Stamp authored detail onto an image ('.' in the stamp is skipped). */
export function stamp(dst: Img, src: Img | string, x: number, y: number): Img {
  return blit(dst, typeof src === 'string' ? img(src) : src, x, y);
}
