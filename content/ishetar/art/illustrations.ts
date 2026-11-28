import Phaser from 'phaser';
import { Canvas, addSheet, bayer, rng } from '../../../src/art/pixel';
import { IllustrationKey } from './keys';

/**
 * PLACEHOLDER CUTSCENE ILLUSTRATIONS (D-092 method, Q-17): two simple procedural pictures for Chapter 1's two
 * illustrated scenes, drawn in flat colour bands like the backdrops. 272x240, a little bigger than the screen so the
 * slow pan has room. The real illustrations replace them by id in catalog.json.
 *   monument  I1, the sea-star monument high above the misty cliffs (autumn dusk)
 *   harbor    I2, Rowena at the harbor wall beside the meat cart, the bay empty of sails
 */
const W = 272;
const H = 240;

const lerp = (a: number, b: number, t: number) => {
  const ch = (s: number) => Math.round(((a >> s) & 255) * (1 - t) + ((b >> s) & 255) * t) & 0xf8;
  return (ch(16) << 16) | (ch(8) << 8) | ch(0);
};

/** A dithered vertical sky from `top` to `bottom`, in four bands. */
function sky(c: Canvas, y0: number, y1: number, top: number, bottom: number): void {
  for (let y = y0; y < y1; y++) {
    const t = (y - y0) / (y1 - y0);
    const band = Math.floor(t * 4) / 4;
    const next = Math.min(1, band + 0.25);
    const into = (t - band) / 0.25;
    for (let x = 0; x < W; x++) c.pixel(x, y, lerp(top, bottom, bayer(x, y) < into * 0.8 ? next : band));
  }
}

function poly(c: Canvas, pts: [number, number][], color: number): void {
  const ys = pts.map((p) => p[1]);
  for (let y = Math.min(...ys); y <= Math.max(...ys); y++) {
    const xs: number[] = [];
    pts.forEach((p, i) => {
      const q = pts[(i + 1) % pts.length];
      if ((p[1] <= y && q[1] > y) || (q[1] <= y && p[1] > y)) xs.push(p[0] + ((y - p[1]) * (q[0] - p[0])) / (q[1] - p[1]));
    });
    xs.sort((a, b) => a - b);
    for (let i = 0; i + 1 < xs.length; i += 2) for (let x = Math.round(xs[i]); x <= Math.round(xs[i + 1]); x++) c.pixel(x, y, color);
  }
}

function star(cx: number, cy: number, r: number): [number, number][] {
  return Array.from({ length: 10 }, (_, i) => {
    const a = -Math.PI / 2 + (i * Math.PI) / 5;
    const rr = i % 2 ? r * 0.45 : r;
    return [Math.round(cx + Math.cos(a) * rr), Math.round(cy + Math.sin(a) * rr)] as [number, number];
  });
}

function monument(): Canvas {
  const c = new Canvas(W, H);
  sky(c, 0, 150, 0x384898, 0xe8a068);
  const r = rng(5);
  for (let i = 0; i < 40; i++) c.pixel(Math.floor(r() * W), Math.floor(r() * 70), 0xf8f0d8); // first stars
  poly(c, [[0, 150], [60, 128], [120, 142], [190, 120], [272, 146], [272, 160], [0, 160]], 0x586890); // far headlands
  c.rect(0, 150, W, H - 150, 0x384868); // the misty sea
  for (let y = 150; y < H; y += 6) for (let x = (y / 6) % 2 ? 0 : 8; x < W; x += 16) c.rect(x, y, 6, 1, 0x587098);
  poly(c, [[60, H], [88, 168], [118, 150], [154, 150], [186, 168], [214, H]], 0x484858); // the cliff
  poly(c, [[88, 168], [118, 150], [154, 150], [186, 168]], 0x686878);
  poly(c, star(136, 120, 26), 0xd0b8a0); // the great sea star
  for (const x of [116, 126, 136, 146, 156]) c.rect(x - 3, 134, 7, 16, 0x888898); // five granite figures
  for (const x of [116, 126, 136, 146, 156]) c.rect(x - 2, 130, 5, 5, 0xa8a8b8);
  return c;
}

function harbor(): Canvas {
  const c = new Canvas(W, H);
  sky(c, 0, 110, 0x7898d8, 0xf8e0b8);
  c.rect(0, 110, W, 70, 0x5078a8); // the empty bay
  for (let y = 112; y < 180; y += 5) for (let x = (y / 5) % 2 ? 0 : 10; x < W; x += 20) c.rect(x, y, 7, 1, 0x88a8d0);
  c.rect(0, 178, W, 62, 0x909090); // the quay
  for (let y = 178; y < H; y += 8) c.rect(0, y, W, 1, 0x686868);
  c.rect(0, 160, W, 20, 0x686878); // the harbor wall
  for (let x = 0; x < W; x += 12) c.rect(x, 160, 1, 20, 0x484858);
  c.rect(0, 158, W, 3, 0xa0a0b0);
  c.rect(92, 190, 96, 24, 0x885830); // the loaded cart
  c.rect(92, 190, 96, 3, 0xb88048);
  for (let i = 0; i < 6; i++) c.rect(100 + i * 14, 180, 10, 10, i % 2 ? 0xc07058 : 0xa05040); // the meat
  for (const x of [104, 172]) {
    c.rect(x - 8, 208, 17, 17, 0x483018);
    c.rect(x - 5, 211, 11, 11, 0x885830);
  }
  c.rect(204, 168, 10, 30, 0xe8e0f0); // Rowena, in white and gold
  c.rect(205, 158, 8, 10, 0xf0c8a0);
  c.rect(204, 156, 10, 4, 0xd8b038);
  c.rect(196, 172, 6, 3, 0xd8b038);
  return c;
}

export function generateIllustrations(scene: Phaser.Scene): void {
  addSheet(scene, IllustrationKey.monument, monument(), W, H, 1);
  addSheet(scene, IllustrationKey.harbor, harbor(), W, H, 1);
}
